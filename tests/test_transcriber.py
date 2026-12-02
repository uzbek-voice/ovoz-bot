"""Asosiy maxfiylik kafolati: audio fayl hech qachon diskda qolmaydi."""

import asyncio
from pathlib import Path

import pytest

from ovoz_bot.transcriber import Transcriber


class FakeBackend:
    def __init__(self, text="salom dunyo", fail=False, delay=0.0):
        self.text, self.fail, self.delay = text, fail, delay
        self.active = 0
        self.max_active = 0
        self.seen_paths = []

    async def transcribe(self, path, duration):
        self.seen_paths.append(path)
        assert Path(path).read_bytes() == b"audio"  # backend chaqirilganda fayl bor
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        await asyncio.sleep(self.delay)
        self.active -= 1
        if self.fail:
            raise RuntimeError("model xatosi")
        return self.text


async def _download(path: Path):
    path.write_bytes(b"audio")


def test_returns_text_and_deletes_file(tmp_path):
    backend = FakeBackend()
    t = Transcriber(backend, tmp_dir=str(tmp_path))
    assert asyncio.run(t.run(_download, 3.0)) == "salom dunyo"
    assert not Path(backend.seen_paths[0]).exists()
    assert list(tmp_path.iterdir()) == []


def test_file_deleted_when_backend_fails(tmp_path):
    t = Transcriber(FakeBackend(fail=True), tmp_dir=str(tmp_path))
    with pytest.raises(RuntimeError):
        asyncio.run(t.run(_download, 3.0))
    assert list(tmp_path.iterdir()) == []


def test_file_deleted_when_download_fails(tmp_path):
    async def bad_download(path: Path):
        path.write_bytes(b"yarim")
        raise ConnectionError("tarmoq")

    t = Transcriber(FakeBackend(), tmp_dir=str(tmp_path))
    with pytest.raises(ConnectionError):
        asyncio.run(t.run(bad_download, 3.0))
    assert list(tmp_path.iterdir()) == []


def test_concurrency_limit(tmp_path):
    backend = FakeBackend(delay=0.05)

    async def main():
        t = Transcriber(backend, tmp_dir=str(tmp_path), max_concurrency=2)
        return await asyncio.gather(*(t.run(_download, 1.0) for _ in range(5)))

    assert asyncio.run(main()) == ["salom dunyo"] * 5
    assert backend.max_active == 2
    assert list(tmp_path.iterdir()) == []


def test_suffix(tmp_path):
    backend = FakeBackend()
    asyncio.run(Transcriber(backend, tmp_dir=str(tmp_path)).run(_download, 1.0, suffix=".mp3"))
    assert backend.seen_paths[0].endswith(".mp3")
