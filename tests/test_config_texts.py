import re

import pytest

from ovoz_bot import texts
from ovoz_bot.config import Config


def test_config_defaults():
    c = Config.from_env({"BOT_TOKEN": "t"})
    assert c.stt_backend == "gigaam"
    assert c.gigaam_head == "e2e"
    assert c.max_seconds == 300 and c.max_concurrency == 1
    assert c.device is None and c.tmp_dir is None
    # trust_remote_code=True: branch nomi emas, aniq commit
    assert re.fullmatch(r"[0-9a-f]{40}", c.gigaam_revision)


def test_config_overrides():
    c = Config.from_env(
        {
            "BOT_TOKEN": "t",
            "STT_BACKEND": "http",
            "STT_URL": "http://x/v1",
            "MAX_SECONDS": "60",
            "DEVICE": "cpu",
        }
    )
    assert (c.stt_backend, c.stt_url, c.max_seconds, c.device) == ("http", "http://x/v1", 60, "cpu")


def test_config_requires_token():
    with pytest.raises(SystemExit):
        Config.from_env({})


def test_http_requires_url():
    with pytest.raises(SystemExit):
        Config.from_env({"BOT_TOKEN": "t", "STT_BACKEND": "http"})


def test_split_message():
    assert texts.split_message("salom dunyo", limit=100) == ["salom dunyo"]
    words = " ".join(["soʻz"] * 500)
    chunks = texts.split_message(words, limit=100)
    assert all(len(c) <= 100 for c in chunks)
    assert " ".join(chunks) == words
    assert texts.split_message("x" * 250, limit=100) == ["x" * 100, "x" * 100, "x" * 50]
    assert texts.split_message("   ") == []


def test_start_mentions_no_storage():
    assert "saqlanmaydi" in texts.START
