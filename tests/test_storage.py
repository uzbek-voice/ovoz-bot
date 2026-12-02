import json
import random
from pathlib import Path

import pytest

from ovoz_bot import texts
from ovoz_bot.export import export
from ovoz_bot.storage import PROFILE_FIELDS, Question, Storage, load_questions

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def store(tmp_path):
    return Storage(tmp_path / "db.sqlite3", secret="test-secret")


def test_speaker_id_is_stable_and_secret_dependent(tmp_path, store):
    assert store.speaker_id(123) == store.speaker_id(123)
    assert store.speaker_id(123) != store.speaker_id(124)
    other = Storage(tmp_path / "other.sqlite3", secret="boshqa")
    assert other.speaker_id(123) != store.speaker_id(123)
    assert "123" not in store.speaker_id(123)


def test_empty_secret_rejected(tmp_path):
    with pytest.raises(ValueError):
        Storage(tmp_path / "x.sqlite3", secret="")


def test_consent_and_profile(store):
    sid = store.speaker_id(1)
    assert not store.has_consent(sid)
    store.give_consent(sid, "v1")
    assert store.has_consent(sid)
    assert store.missing_profile_field(sid) == "region"
    for field in PROFILE_FIELDS:
        store.set_profile(sid, field, "x")
    assert store.missing_profile_field(sid) is None
    with pytest.raises(ValueError):
        store.set_profile(sid, "speaker_id; DROP TABLE speakers", "x")


def test_next_question_prefers_unanswered_and_least_answered(store):
    qs = [Question("a", "A"), Question("b", "B"), Question("c", "C")]
    s1, s2 = store.speaker_id(1), store.speaker_id(2)
    for sid in (s1, s2):
        store.give_consent(sid, "v1")
    store.add_recording(s2, "a", "x.ogg", 5)
    store.add_recording(s2, "b", "y.ogg", 5)
    # s1 hech narsaga javob bermagan; eng kam javob olgan savol — "c"
    assert store.next_question(s1, qs, random.Random(0)).id == "c"
    store.add_recording(s1, "c", "z.ogg", 5)
    # s1 uchun qolganlar a va b — ikkalasi ham 1 martadan
    assert store.next_question(s1, qs, random.Random(0)).id in ("a", "b")


def test_stats_and_delete(store, tmp_path):
    sid = store.speaker_id(1)
    store.give_consent(sid, "v1")
    f = tmp_path / "r.ogg"
    f.write_bytes(b"ogg")
    store.add_recording(sid, "a", str(f), 12.5)
    assert store.stats(sid) == (1, 12.5)
    assert store.stats() == (1, 12.5)
    assert store.delete_speaker(sid) == [str(f)]
    assert store.stats() == (0, 0.0)
    assert store.get_speaker(sid) is None


def test_export(store, tmp_path):
    sid = store.speaker_id(1)
    store.give_consent(sid, "v1")
    store.set_profile(sid, "region", "Xorazm")
    store.add_recording(sid, "q1", str(tmp_path / "audio" / "a.ogg"), 7.0)
    out = tmp_path / "out" / "m.jsonl"
    assert export(store, out) == 1
    row = json.loads(out.read_text(encoding="utf-8"))
    assert row["audio"] == "../audio/a.ogg"
    assert row["text"] == "" and row["domain"] == "spontaneous"
    assert row["region"] == "Xorazm" and row["speaker"] == sid


def test_questions_file():
    qs = load_questions(ROOT / "prompts" / "savollar.txt")
    assert len(qs) >= 50
    assert len({q.id for q in qs}) == len(qs)
    assert not any(q.text.startswith("#") for q in qs)


def test_profile_options_fit_callback_data():
    # Telegram callback_data 64 baytdan oshmasligi kerak
    for field, options in texts.PROFILE_OPTIONS.items():
        assert len(f"p:{field}:{len(options) - 1}".encode()) <= 64


def test_consent_version(store):
    sid = store.speaker_id(7)
    store.give_consent(sid, "v1")
    assert store.has_consent(sid)
    assert store.has_consent(sid, "v1")
    assert not store.has_consent(sid, "v2")  # matn yangilansa qayta rozilik kerak
    store.give_consent(sid, "v2")
    assert store.has_consent(sid, "v2")


def test_consent_file_matches_version_and_has_placeholders():
    text = (ROOT / "consent" / "rozilik.md").read_text(encoding="utf-8")
    assert f"Versiya: {texts.CONSENT_VERSION}" in text
    # operator ma'lumotlari to'ldirilmaguncha bot ishga tushmasligi kerak
    with pytest.raises(SystemExit, match="to'ldirilmagan"):
        texts.check_consent_text(text)
    filled = text.replace(
        "[TO'LDIRING: F.I.Sh. yoki tashkilot nomi, manzili]", "Ism Familiya, Toshkent"
    ).replace("[TO'LDIRING: elektron pochta]", "info@example.uz")
    texts.check_consent_text(filled)


def test_split_message():
    text = (ROOT / "consent" / "rozilik.md").read_text(encoding="utf-8")
    chunks = texts.split_message(text, limit=1000)
    assert all(len(c) <= 1000 for c in chunks)
    assert "\n\n".join(chunks) == text.strip()
    assert texts.split_message("x" * 2500, limit=1000) == ["x" * 1000, "x" * 1000, "x" * 500]
