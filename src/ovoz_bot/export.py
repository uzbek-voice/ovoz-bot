"""Yig'ilgan yozuvlarni uzstt manifestiga (JSONL) eksport qilish.

    python -m ovoz_bot.export --data-dir data --out ovoz_manifest.jsonl

Matn bo'sh bo'ladi: keyin uzstt'da avtomatik belgilanadi va odam tekshiradi.
Audio OGG/Opus formatida; o'qitishdan oldin 16 kHz WAV/FLAC'ga o'tkaziladi.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .storage import Storage

LICENSE = "CC-BY-4.0"


def export(store: Storage, out: Path) -> int:
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(out, "w", encoding="utf-8") as f:
        for r in store.export_rows():
            item = {
                "id": f"ovoz-{r['id']}",
                "audio": os.path.relpath(r["path"], out.parent),
                "text": "",
                "domain": "spontaneous",
                "duration": r["duration"],
                "source": "ovoz-bot",
                "license": LICENSE,
                "speaker": r["speaker_id"],
                "question_id": r["question_id"],
                "region": r["region"],
                "age_group": r["age_group"],
                "gender": r["gender"],
                "consent_version": r["consent_version"],
            }
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
            n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Yozuvlarni manifestga eksport qilish")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get("DATA_DIR", "data")))
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(argv)
    secret = os.environ.get("SPEAKER_SECRET")
    if not secret:
        raise SystemExit("SPEAKER_SECRET o'rnatilmagan")
    n = export(Storage(args.data_dir / "ovoz.sqlite3", secret), args.out)
    print(f"{n} ta yozuv eksport qilindi", file=sys.stderr)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
