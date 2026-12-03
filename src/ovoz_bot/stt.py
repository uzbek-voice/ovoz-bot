"""Nutqni matnga o'giruvchi backendlar. Hech biri audio yoki matnni saqlamaydi."""

from __future__ import annotations

import asyncio
import os
from typing import Any, Protocol

import aiohttp

from .config import GIGAAM_REVISION, Config


class Backend(Protocol):
    async def transcribe(self, path: str, duration: float) -> str: ...


class GigaAMBackend:
    """GigaAM-Multilingual-v2 (MIT) — model shu serverning o'zida ishlaydi.

    Model ``trust_remote_code=True`` bilan yuklanadi, shuning uchun ``revision``
    standart holatda aniq commit hash'ga mahkamlangan.

    ``longform_after`` soniyadan uzun audio ``transcribe_longform`` (modelning ichidagi
    VAD) bilan ishlanadi. Qisqa yo'l bo'sh natija qaytarsa ham longform bilan qayta
    uriniladi: pauzali audioda qisqa yo'l ba'zan hech narsa chiqarmaydi.
    """

    def __init__(
        self,
        model_name: str = "ai-sage/GigaAM-Multilingual-v2",
        revision: str = GIGAAM_REVISION,
        language: str = "auto",
        head: str = "e2e",
        device: str | None = None,
        longform_after: float = 25.0,
        model: Any = None,
    ) -> None:
        if head not in ("raw", "e2e"):
            raise ValueError("head 'raw' yoki 'e2e' bo'lishi kerak")
        self.language = language
        self.head = head
        self.longform_after = longform_after
        self.model = model if model is not None else self._load(model_name, revision, language, device)

    @staticmethod
    def _load(model_name: str, revision: str, language: str, device: str | None) -> Any:
        import torch
        from transformers import AutoModel

        device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        return AutoModel.from_pretrained(
            model_name,
            revision=revision,
            trust_remote_code=True,
            language=language,
            device=device,
            fp16_encoder=device.startswith("cuda"),
        ).eval()

    def _transcribe_sync(self, path: str, duration: float) -> str:
        longform = hasattr(self.model, "transcribe_longform")
        if not (longform and duration > self.longform_after):
            text = self.model.transcribe(path, language=self.language)[self.head].text.strip()
            if text or not longform:
                return text
        result = self.model.transcribe_longform(path)
        return " ".join(seg.text.strip() for seg in result[self.head].segments).strip()

    async def transcribe(self, path: str, duration: float) -> str:
        return await asyncio.to_thread(self._transcribe_sync, path, duration)


class HTTPBackend:
    """OpenAI uslubidagi ``/v1/audio/transcriptions`` endpoint (masalan, uzstt serveri)."""

    def __init__(
        self, url: str, api_key: str | None = None, model: str = "uzstt", timeout: float = 120
    ) -> None:
        self.url = url
        self.api_key = api_key
        self.model = model
        self.timeout = aiohttp.ClientTimeout(total=timeout)

    async def transcribe(self, path: str, duration: float) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        with open(path, "rb") as f:
            form = aiohttp.FormData()
            form.add_field("model", self.model)
            form.add_field(
                "file", f, filename=os.path.basename(path), content_type="application/octet-stream"
            )
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(self.url, data=form, headers=headers) as resp:
                    resp.raise_for_status()
                    data = await resp.json()
        return str(data["text"]).strip()


def create_backend(config: Config) -> Backend:
    if config.stt_backend == "gigaam":
        return GigaAMBackend(
            model_name=config.gigaam_model,
            revision=config.gigaam_revision,
            language=config.gigaam_language,
            head=config.gigaam_head,
            device=config.device,
        )
    if config.stt_backend == "http":
        return HTTPBackend(config.stt_url or "", api_key=config.stt_api_key)
    raise SystemExit(f"Noma'lum STT_BACKEND: {config.stt_backend} (gigaam yoki http)")
