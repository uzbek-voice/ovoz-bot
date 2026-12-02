"""Bot matnlari. Tahrirlash uchun bir joyda."""

TELEGRAM_LIMIT = 4000
#: Telegram botlari 20 MB dan katta faylni yuklab ololmaydi
MAX_FILE_BYTES = 20 * 1024 * 1024

START = (
    "Assalomu alaykum! Menga <b>ovozli xabar</b> yoki <b>audio fayl</b> yuboring — "
    "uni o'zbekcha matnga aylantirib beraman.\n\n"
    "🔒 Ovozingiz ham, matn ham <b>saqlanmaydi</b>: audio matnga o'girilgandan keyin darhol o'chiriladi.\n\n"
    "Bu <b>uzbek-voice</b> loyihasining ochiq va bepul boti."
)
HELP = (
    "Ovozli xabar yoki audio fayl yuboring — matnini qaytaraman.\n"
    "Maksimal uzunlik: {max_minutes} daqiqa, hajmi 20 MB gacha.\n"
    "Ovozingiz va matn saqlanmaydi."
)
SEND_VOICE = "Ovozli xabar yoki audio fayl yuboring 🎙"
TOO_LONG = "Audio juda uzun. Hozircha {max_minutes} daqiqagacha audio qabul qilinadi."
TOO_BIG = "Fayl juda katta (20 MB dan oshmasligi kerak)."
EMPTY = "Nutq topilmadi 🤷"
ERROR = "Xatolik yuz berdi, birozdan keyin qayta urinib ko'ring."


def split_message(text: str, limit: int = TELEGRAM_LIMIT) -> list[str]:
    """Uzun matnni Telegram chekloviga sig'adigan bo'laklarga bo'ladi (iloji bo'lsa so'z chegarasida)."""
    chunks: list[str] = []
    text = text.strip()
    while len(text) > limit:
        cut = text.rfind(" ", 0, limit)
        if cut <= 0:
            cut = limit
        chunks.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    if text:
        chunks.append(text)
    return chunks
