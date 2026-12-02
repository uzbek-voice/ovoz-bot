"""Audio -> matn. Audio faqat vaqtinchalik faylda turadi va natija olingach darhol o'chiriladi."""

from __future__ import annotations

import asyncio
import os
import tempfile
from collections.abc import Awaitable, Callable
from pathlib import Path

from .stt import Backend

Download = Callable[[Path], Awaitable[object]]


class Transcriber:
    def __init__(self, backend: Backend, tmp_dir: str | None = None, max_concurrency: int = 1) -> None:
        self.backend = backend
        self.tmp_dir = tmp_dir
        self._sem = asyncio.Semaphore(max_concurrency)

    async def run(self, download: Download, duration: float, suffix: str = ".ogg") -> str:
        """``download(path)`` audioni vaqtinchalik faylga yozadi; natijadan keyin fayl o'chiriladi
        (xato bo'lsa ham)."""
        fd, name = tempfile.mkstemp(prefix="ovoz-", suffix=suffix, dir=self.tmp_dir)
        os.close(fd)
        path = Path(name)
        try:
            await download(path)
            async with self._sem:
                return await self.backend.transcribe(str(path), duration)
        finally:
            path.unlink(missing_ok=True)
