"""SQLite ombori: yozuvchilar (taxallus bilan), rozilik va ovoz yozuvlari.

Telegram ID saqlanmaydi. Uning o'rniga maxfiy kalit bilan hisoblangan taxallus
(``speaker_id``) saqlanadi: bir odamning yozuvlarini bog'lash va so'rovi bilan
o'chirish mumkin, lekin bazadan uning Telegram akkauntini topib bo'lmaydi.
"""

from __future__ import annotations

import hashlib
import hmac
import random
import sqlite3
import time
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

PROFILE_FIELDS = ("region", "age_group", "gender")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS speakers (
    speaker_id TEXT PRIMARY KEY,
    consent_version TEXT,
    consent_at REAL,
    region TEXT,
    age_group TEXT,
    gender TEXT,
    current_question TEXT,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS recordings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    speaker_id TEXT NOT NULL REFERENCES speakers(speaker_id),
    question_id TEXT,
    path TEXT NOT NULL,
    duration REAL NOT NULL,
    created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rec_speaker ON recordings(speaker_id);
CREATE INDEX IF NOT EXISTS idx_rec_question ON recordings(question_id);
"""


@dataclass(frozen=True)
class Question:
    id: str
    text: str


def load_questions(path: str | Path) -> list[Question]:
    """Har qatorda bitta savol; ``#`` bilan boshlangan qatorlar izoh.
    Savol ID'si — uning matnidan olingan qisqa hash (tartib o'zgarsa ham saqlanadi)."""
    questions = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        qid = hashlib.sha1(line.encode("utf-8")).hexdigest()[:10]
        questions.append(Question(qid, line))
    return questions


class Storage:
    def __init__(self, db_path: str | Path, secret: str) -> None:
        if not secret:
            raise ValueError("SPEAKER_SECRET bo'sh bo'lmasligi kerak")
        self._secret = secret.encode("utf-8")
        self.db = sqlite3.connect(str(db_path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(_SCHEMA)

    # -- yozuvchilar --------------------------------------------------------

    def speaker_id(self, telegram_id: int) -> str:
        return hmac.new(self._secret, str(telegram_id).encode(), hashlib.sha256).hexdigest()[:20]

    def get_speaker(self, sid: str) -> sqlite3.Row | None:
        return self.db.execute("SELECT * FROM speakers WHERE speaker_id = ?", (sid,)).fetchone()

    def give_consent(self, sid: str, version: str) -> None:
        now = time.time()
        with self.db:
            self.db.execute(
                "INSERT INTO speakers (speaker_id, consent_version, consent_at, created_at) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(speaker_id) DO UPDATE SET consent_version = excluded.consent_version, "
                "consent_at = excluded.consent_at",
                (sid, version, now, now),
            )

    def has_consent(self, sid: str, version: str | None = None) -> bool:
        """Rozilik berilganmi. ``version`` berilsa — aynan shu versiyadagi matnga."""
        row = self.get_speaker(sid)
        if not row or not row["consent_version"]:
            return False
        return version is None or row["consent_version"] == version

    def set_profile(self, sid: str, field: str, value: str) -> None:
        if field not in PROFILE_FIELDS:
            raise ValueError(f"noma'lum maydon: {field}")
        with self.db:
            self.db.execute(f"UPDATE speakers SET {field} = ? WHERE speaker_id = ?", (value, sid))

    def missing_profile_field(self, sid: str) -> str | None:
        row = self.get_speaker(sid)
        if row is None:
            return PROFILE_FIELDS[0]
        for field in PROFILE_FIELDS:
            if not row[field]:
                return field
        return None

    def set_current_question(self, sid: str, qid: str | None) -> None:
        with self.db:
            self.db.execute("UPDATE speakers SET current_question = ? WHERE speaker_id = ?", (qid, sid))

    # -- yozuvlar -----------------------------------------------------------

    def add_recording(self, sid: str, question_id: str | None, path: str, duration: float) -> int:
        with self.db:
            cur = self.db.execute(
                "INSERT INTO recordings (speaker_id, question_id, path, duration, created_at) VALUES (?, ?, ?, ?, ?)",
                (sid, question_id, path, duration, time.time()),
            )
        return int(cur.lastrowid or 0)

    def next_question(
        self, sid: str, questions: Sequence[Question], rng: random.Random | None = None
    ) -> Question:
        """Bu odam hali javob bermagan savollardan, umuman eng kam javob olganini tanlaydi."""
        if not questions:
            raise ValueError("savollar ro'yxati bo'sh")
        rng = rng or random.Random()
        answered = {
            r[0] for r in self.db.execute("SELECT question_id FROM recordings WHERE speaker_id = ?", (sid,))
        }
        counts = dict(
            self.db.execute("SELECT question_id, COUNT(*) FROM recordings GROUP BY question_id").fetchall()
        )
        pool = [q for q in questions if q.id not in answered] or list(questions)
        least = min(counts.get(q.id, 0) for q in pool)
        return rng.choice([q for q in pool if counts.get(q.id, 0) == least])

    def stats(self, sid: str | None = None) -> tuple[int, float]:
        """(yozuvlar soni, jami soniya) — bitta odam yoki hamma uchun."""
        if sid is None:
            row = self.db.execute("SELECT COUNT(*), COALESCE(SUM(duration), 0) FROM recordings").fetchone()
        else:
            row = self.db.execute(
                "SELECT COUNT(*), COALESCE(SUM(duration), 0) FROM recordings WHERE speaker_id = ?", (sid,)
            ).fetchone()
        return int(row[0]), float(row[1])

    def delete_speaker(self, sid: str) -> list[str]:
        """Odamning barcha ma'lumotini o'chiradi. O'chirilishi kerak bo'lgan fayllar ro'yxatini qaytaradi."""
        paths = [r[0] for r in self.db.execute("SELECT path FROM recordings WHERE speaker_id = ?", (sid,))]
        with self.db:
            self.db.execute("DELETE FROM recordings WHERE speaker_id = ?", (sid,))
            self.db.execute("DELETE FROM speakers WHERE speaker_id = ?", (sid,))
        return paths

    def export_rows(self) -> Iterator[sqlite3.Row]:
        yield from self.db.execute(
            "SELECT r.id, r.speaker_id, r.question_id, r.path, r.duration, r.created_at, "
            "s.region, s.age_group, s.gender, s.consent_version "
            "FROM recordings r JOIN speakers s USING (speaker_id) ORDER BY r.id"
        )
