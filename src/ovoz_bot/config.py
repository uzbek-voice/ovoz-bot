from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

# GigaAM "rnnt" branchining 2026-12-02 dagi commit'i. Model trust_remote_code=True bilan
# yuklanadi, shuning uchun branch emas, aniq commit.
GIGAAM_REVISION = "c21483b5e185ff32f6fb2e2c801f92f4e7fbfee8"


@dataclass(frozen=True)
class Config:
    bot_token: str
    stt_backend: str = "gigaam"
    gigaam_model: str = "ai-sage/GigaAM-Multilingual-v2"
    gigaam_revision: str = GIGAAM_REVISION
    gigaam_language: str = "auto"
    gigaam_head: str = "e2e"
    device: str | None = None
    stt_url: str | None = None
    stt_api_key: str | None = None
    max_seconds: int = 300
    max_concurrency: int = 1
    tmp_dir: str | None = None

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> Config:
        if not env.get("BOT_TOKEN"):
            raise SystemExit("BOT_TOKEN o'rnatilmagan (.env.example ga qarang)")
        backend = env.get("STT_BACKEND", "gigaam")
        if backend == "http" and not env.get("STT_URL"):
            raise SystemExit("STT_BACKEND=http uchun STT_URL kerak")
        return cls(
            bot_token=env["BOT_TOKEN"],
            stt_backend=backend,
            gigaam_model=env.get("GIGAAM_MODEL", cls.gigaam_model),
            gigaam_revision=env.get("GIGAAM_REVISION", cls.gigaam_revision),
            gigaam_language=env.get("GIGAAM_LANGUAGE", cls.gigaam_language),
            gigaam_head=env.get("GIGAAM_HEAD", cls.gigaam_head),
            device=env.get("DEVICE") or None,
            stt_url=env.get("STT_URL") or None,
            stt_api_key=env.get("STT_API_KEY") or None,
            max_seconds=int(env.get("MAX_SECONDS", cls.max_seconds)),
            max_concurrency=int(env.get("MAX_CONCURRENCY", cls.max_concurrency)),
            tmp_dir=env.get("TMP_DIR") or None,
        )
