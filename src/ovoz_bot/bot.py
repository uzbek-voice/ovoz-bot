"""Telegram bot (aiogram 3): rozilik -> profil -> savol -> ovozli javob."""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from datetime import date
from pathlib import Path

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from . import texts
from .config import Config
from .storage import PROFILE_FIELDS, Question, Storage, load_questions
from .texts import check_consent_text

log = logging.getLogger("ovoz_bot")
router = Router()


def _kb(rows: list[list[tuple[str, str]]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows]
    )


def _profile_kb(field: str) -> InlineKeyboardMarkup:
    options = texts.PROFILE_OPTIONS[field]
    rows = [options[i : i + 2] for i in range(0, len(options), 2)]
    return _kb([[(o, f"p:{field}:{options.index(o)}") for o in row] for row in rows])


async def _ask_next(message: Message, store: Storage, questions: list[Question], sid: str) -> None:
    field = store.missing_profile_field(sid)
    if field:
        await message.answer(texts.ASK_PROFILE[field], reply_markup=_profile_kb(field))
        return
    q = store.next_question(sid, questions)
    store.set_current_question(sid, q.id)
    await message.answer(texts.QUESTION.format(text=q.text))


@router.message(CommandStart())
async def cmd_start(message: Message, store: Storage, questions: list[Question]) -> None:
    sid = store.speaker_id(message.from_user.id)
    if store.has_consent(sid, texts.CONSENT_VERSION):
        await _ask_next(message, store, questions, sid)
        return
    await message.answer(texts.START)
    await message.answer(
        texts.CONSENT_SUMMARY,
        reply_markup=_kb([[(texts.BTN_AGREE, "consent:yes"), (texts.BTN_DECLINE, "consent:no")]]),
    )


@router.message(Command("rozilik"))
async def cmd_consent_text(message: Message, consent_text: str) -> None:
    for chunk in texts.split_message(consent_text):
        await message.answer(chunk, parse_mode=None)


@router.callback_query(F.data.startswith("consent:"))
async def on_consent(cb: CallbackQuery, store: Storage, questions: list[Question]) -> None:
    await cb.message.edit_reply_markup(reply_markup=None)
    if cb.data == "consent:no":
        await cb.message.answer(texts.DECLINED)
    else:
        sid = store.speaker_id(cb.from_user.id)
        store.give_consent(sid, texts.CONSENT_VERSION)
        await cb.message.answer(texts.RULES)
        await _ask_next(cb.message, store, questions, sid)
    await cb.answer()


@router.callback_query(F.data.startswith("p:"))
async def on_profile(cb: CallbackQuery, store: Storage, questions: list[Question]) -> None:
    _, field, idx = cb.data.split(":")
    sid = store.speaker_id(cb.from_user.id)
    if field in PROFILE_FIELDS and store.has_consent(sid, texts.CONSENT_VERSION):
        store.set_profile(sid, field, texts.PROFILE_OPTIONS[field][int(idx)])
        await cb.message.edit_reply_markup(reply_markup=None)
        await _ask_next(cb.message, store, questions, sid)
    await cb.answer()


@router.message(Command("keyingi"))
async def cmd_next(message: Message, store: Storage, questions: list[Question]) -> None:
    sid = store.speaker_id(message.from_user.id)
    if not store.has_consent(sid, texts.CONSENT_VERSION):
        await message.answer(texts.NEED_CONSENT)
        return
    await _ask_next(message, store, questions, sid)


@router.message(Command("statistika"))
async def cmd_stats(message: Message, store: Storage) -> None:
    count, seconds = store.stats(store.speaker_id(message.from_user.id))
    total_count, total_seconds = store.stats()
    await message.answer(
        texts.STATS.format(
            count=count, minutes=seconds / 60, total_count=total_count, total_hours=total_seconds / 3600
        )
    )


@router.message(Command("ochirish"))
async def cmd_delete(message: Message) -> None:
    await message.answer(
        texts.DELETE_CONFIRM,
        reply_markup=_kb([[(texts.BTN_DELETE, "delete:yes"), (texts.BTN_CANCEL, "delete:no")]]),
    )


@router.callback_query(F.data.startswith("delete:"))
async def on_delete(cb: CallbackQuery, store: Storage) -> None:
    await cb.message.edit_reply_markup(reply_markup=None)
    if cb.data == "delete:yes":
        paths = store.delete_speaker(store.speaker_id(cb.from_user.id))
        for p in paths:
            Path(p).unlink(missing_ok=True)
        await cb.message.answer(texts.DELETED.format(count=len(paths)))
    else:
        await cb.message.answer(texts.CANCELLED)
    await cb.answer()


@router.message(Command("yordam", "help"))
async def cmd_help(message: Message) -> None:
    await message.answer(texts.HELP)


@router.message(F.voice)
async def on_voice(
    message: Message, bot: Bot, store: Storage, questions: list[Question], config: Config
) -> None:
    sid = store.speaker_id(message.from_user.id)
    if not store.has_consent(sid, texts.CONSENT_VERSION):
        await message.answer(texts.NEED_CONSENT)
        return
    speaker = store.get_speaker(sid)
    if store.missing_profile_field(sid):
        await _ask_next(message, store, questions, sid)
        return
    duration = message.voice.duration
    if duration < config.min_seconds:
        await message.answer(texts.TOO_SHORT.format(min=config.min_seconds))
        return
    if duration > config.max_seconds:
        await message.answer(texts.TOO_LONG.format(max=config.max_seconds))
        return

    folder = config.data_dir / "audio" / date.today().isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{sid}_{uuid.uuid4().hex[:12]}.ogg"
    await bot.download(message.voice, destination=path)
    store.add_recording(sid, speaker["current_question"], str(path), float(duration))

    today_start = time.mktime(date.today().timetuple())
    today = store.db.execute(
        "SELECT COUNT(*) FROM recordings WHERE speaker_id = ? AND created_at >= ?", (sid, today_start)
    ).fetchone()[0]
    await message.answer(texts.THANKS.format(count=today))
    await _ask_next(message, store, questions, sid)


@router.message()
async def on_other(message: Message) -> None:
    await message.answer(texts.SEND_VOICE)


async def run(config: Config) -> None:
    config.data_dir.mkdir(parents=True, exist_ok=True)
    store = Storage(config.data_dir / "ovoz.sqlite3", config.speaker_secret)
    questions = load_questions(config.questions_path)
    consent_text = config.consent_path.read_text(encoding="utf-8")
    check_consent_text(consent_text)
    log.info("%d ta savol yuklandi", len(questions))

    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(store=store, questions=questions, config=config, consent_text=consent_text)
    dp.include_router(router)
    await dp.start_polling(bot)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    asyncio.run(run(Config.from_env()))
