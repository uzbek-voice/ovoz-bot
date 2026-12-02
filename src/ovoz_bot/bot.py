"""Telegram bot (aiogram 3): ovozli xabar -> matn. Hech narsa saqlanmaydi.

Loglarga faqat audio uzunligi va ishlov vaqti yoziladi: matn, foydalanuvchi ID'si yoki
fayl nomi yozilmaydi.
"""

from __future__ import annotations

import asyncio
import logging
import time
from pathlib import Path

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatAction, ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from . import texts
from .config import Config
from .stt import create_backend
from .transcriber import Transcriber

log = logging.getLogger("ovoz_bot")
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(texts.START)


@router.message(Command("yordam", "help"))
async def cmd_help(message: Message, config: Config) -> None:
    await message.answer(texts.HELP.format(max_minutes=config.max_seconds // 60))


@router.message(F.voice | F.audio)
async def on_audio(message: Message, bot: Bot, transcriber: Transcriber, config: Config) -> None:
    media = message.voice or message.audio
    duration = float(media.duration or 0)
    if duration > config.max_seconds:
        await message.reply(texts.TOO_LONG.format(max_minutes=config.max_seconds // 60))
        return
    if media.file_size and media.file_size > texts.MAX_FILE_BYTES:
        await message.reply(texts.TOO_BIG)
        return

    suffix = ".ogg"
    if message.audio and message.audio.file_name:
        suffix = Path(message.audio.file_name).suffix or ".mp3"

    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    started = time.perf_counter()
    try:
        text = await transcriber.run(lambda path: bot.download(media, destination=path), duration, suffix)
    except Exception as e:  # noqa: BLE001 — foydalanuvchiga xabar beramiz, matnni loglamaymiz
        log.warning("STT xatosi: %s", type(e).__name__)
        await message.reply(texts.ERROR)
        return
    log.info("audio %.0f s, ishlov %.1f s", duration, time.perf_counter() - started)

    if not text:
        await message.reply(texts.EMPTY)
        return
    for chunk in texts.split_message(text):
        await message.reply(chunk, parse_mode=None)


@router.message()
async def on_other(message: Message) -> None:
    await message.answer(texts.SEND_VOICE)


async def run(config: Config) -> None:
    backend = create_backend(config)
    transcriber = Transcriber(backend, tmp_dir=config.tmp_dir, max_concurrency=config.max_concurrency)
    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(transcriber=transcriber, config=config)
    dp.include_router(router)
    log.info("STT backend: %s", config.stt_backend)
    await dp.start_polling(bot)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    asyncio.run(run(Config.from_env()))
