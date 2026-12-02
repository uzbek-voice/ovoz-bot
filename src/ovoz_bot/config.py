from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Config:
    bot_token: str
    speaker_secret: str
    data_dir: Path
    questions_path: Path
    consent_path: Path
    min_seconds: int = 3
    max_seconds: int = 120

    @classmethod
    def from_env(cls) -> Config:
        missing = [k for k in ("BOT_TOKEN", "SPEAKER_SECRET") if not os.environ.get(k)]
        if missing:
            raise SystemExit(
                f"Muhit o'zgaruvchilari o'rnatilmagan: {', '.join(missing)} (.env.example ga qarang)"
            )
        return cls(
            bot_token=os.environ["BOT_TOKEN"],
            speaker_secret=os.environ["SPEAKER_SECRET"],
            data_dir=Path(os.environ.get("DATA_DIR", "data")),
            questions_path=Path(os.environ.get("QUESTIONS_PATH", ROOT / "prompts" / "savollar.txt")),
            consent_path=Path(os.environ.get("CONSENT_PATH", ROOT / "consent" / "rozilik.md")),
            min_seconds=int(os.environ.get("MIN_SECONDS", 3)),
            max_seconds=int(os.environ.get("MAX_SECONDS", 120)),
        )
