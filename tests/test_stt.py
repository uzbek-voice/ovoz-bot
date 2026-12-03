import asyncio
from types import SimpleNamespace

import pytest
from aiohttp import web

from ovoz_bot.config import Config
from ovoz_bot.stt import GigaAMBackend, HTTPBackend, create_backend


class FakeGigaAM:
    def __init__(self):
        self.calls = []

    def transcribe(self, path, language=None):
        self.calls.append(("short", language))
        return {"raw": SimpleNamespace(text="salom dunyo "), "e2e": SimpleNamespace(text="Salom, dunyo!")}

    def transcribe_longform(self, path):
        self.calls.append(("long", None))
        segs = [SimpleNamespace(text="Birinchi gap."), SimpleNamespace(text=" Ikkinchi gap. ")]
        return {"e2e": SimpleNamespace(segments=segs), "raw": SimpleNamespace(segments=segs)}


def test_gigaam_short_and_long():
    model = FakeGigaAM()
    backend = GigaAMBackend(model=model, language="auto", head="e2e", longform_after=25)
    assert asyncio.run(backend.transcribe("a.ogg", 10)) == "Salom, dunyo!"
    assert asyncio.run(backend.transcribe("a.ogg", 90)) == "Birinchi gap. Ikkinchi gap."
    assert model.calls == [("short", "auto"), ("long", None)]


def test_gigaam_raw_head():
    backend = GigaAMBackend(model=FakeGigaAM(), head="raw")
    assert asyncio.run(backend.transcribe("a.ogg", 3)) == "salom dunyo"


def test_gigaam_bad_head():
    with pytest.raises(ValueError):
        GigaAMBackend(model=FakeGigaAM(), head="boshqa")


def test_gigaam_empty_short_result_retries_longform():
    # Real modelda: pauzali 14 s audio qisqa yo'lda bo'sh, longform'da to'liq chiqdi
    model = FakeGigaAM()
    model.transcribe = lambda path, language=None: (
        model.calls.append(("short", language)) or {"e2e": SimpleNamespace(text="  ")}
    )
    backend = GigaAMBackend(model=model, head="e2e")
    assert asyncio.run(backend.transcribe("a.ogg", 14)) == "Birinchi gap. Ikkinchi gap."
    assert model.calls == [("short", "auto"), ("long", None)]


def test_gigaam_empty_without_longform_stays_empty():
    model = SimpleNamespace(transcribe=lambda path, language=None: {"e2e": SimpleNamespace(text="")})
    assert asyncio.run(GigaAMBackend(model=model).transcribe("a.ogg", 5)) == ""


def test_gigaam_without_longform_falls_back():
    model = SimpleNamespace(transcribe=lambda path, language=None: {"e2e": SimpleNamespace(text="uzun matn")})
    backend = GigaAMBackend(model=model)
    assert asyncio.run(backend.transcribe("a.ogg", 120)) == "uzun matn"


def test_http_backend(tmp_path):
    audio = tmp_path / "a.ogg"
    audio.write_bytes(b"audio-bytes")
    received = {}

    async def handler(request):
        received["auth"] = request.headers.get("Authorization")
        form = await request.post()
        received["model"] = form["model"]
        received["file"] = form["file"].file.read()
        return web.json_response({"text": " Salom! "})

    async def main():
        app = web.Application()
        app.router.add_post("/v1/audio/transcriptions", handler)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = runner.addresses[0][1]
        try:
            backend = HTTPBackend(f"http://127.0.0.1:{port}/v1/audio/transcriptions", api_key="kalit")
            return await backend.transcribe(str(audio), 1.0)
        finally:
            await runner.cleanup()

    assert asyncio.run(main()) == "Salom!"
    assert received == {"auth": "Bearer kalit", "model": "uzstt", "file": b"audio-bytes"}


def test_create_backend_http():
    backend = create_backend(Config(bot_token="x", stt_backend="http", stt_url="http://localhost/v1"))
    assert isinstance(backend, HTTPBackend)


def test_create_backend_unknown():
    with pytest.raises(SystemExit):
        create_backend(Config(bot_token="x", stt_backend="nimadir"))
