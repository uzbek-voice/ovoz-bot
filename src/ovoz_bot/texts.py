"""Bot matnlari. Tahrirlash uchun bir joyda."""

# consent/rozilik.md dagi versiya bilan bir xil bo'lishi shart. Matn o'zgarsa versiyani
# oshiring — bot hamma foydalanuvchidan qaytadan rozilik so'raydi.
CONSENT_VERSION = "2026-12-v2"

PLACEHOLDER = "[TO'LDIRING"
TELEGRAM_LIMIT = 4000


def check_consent_text(text: str) -> None:
    """Rozilik matni ishga tushirishga tayyorligini tekshiradi."""
    if PLACEHOLDER in text:
        raise SystemExit(
            "consent/rozilik.md da to'ldirilmagan joylar bor (operator nomi va aloqa). "
            "Ularni to'ldirmasdan bot ishga tushmaydi."
        )
    if f"Versiya: {CONSENT_VERSION}" not in text:
        raise SystemExit(
            f"consent/rozilik.md versiyasi texts.CONSENT_VERSION ({CONSENT_VERSION}) bilan mos emas"
        )


def split_message(text: str, limit: int = TELEGRAM_LIMIT) -> list[str]:
    """Uzun matnni Telegram chekloviga sig'adigan bo'laklarga paragraf bo'yicha bo'ladi."""
    chunks: list[str] = []
    current = ""
    for para in text.strip().split("\n\n"):
        while len(para) > limit:  # juda uzun paragraf
            chunks.append(para[:limit])
            para = para[limit:]
        candidate = f"{current}\n\n{para}" if current else para
        if len(candidate) > limit:
            chunks.append(current)
            current = para
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


START = (
    "Assalomu alaykum! Bu <b>uzbek-voice</b> loyihasining boti.\n\n"
    "Biz o'zbek tili uchun <b>ochiq va bepul</b> nutqni tanish dasturini yaratyapmiz. "
    "Buning uchun turli odamlarning tabiiy, erkin nutqi kerak.\n\n"
    "Bot sizga savol beradi, siz esa <b>ovozli xabar</b> bilan o'z so'zlaringiz bilan javob berasiz. "
    "Bitta javob 10–60 soniya bo'lsa yetarli."
)

CONSENT_SUMMARY = (
    "<b>Davom etishdan oldin — qisqacha:</b>\n"
    "• Siz 18 yoshdan kattasiz.\n"
    "• Ovozingiz, viloyatingiz, yosh guruhingiz va jinsingiz saqlanadi. "
    "Telegram ismingiz, raqamingiz va ID'ingiz saqlanmaydi.\n"
    "• Yozuvlar O'zbekistondagi serverda saqlanadi.\n"
    "• Yozuvlar matni bilan birga <b>ochiq to'plam</b> (CC BY 4.0) sifatida internetda, "
    "jumladan chet elda ham e'lon qilinishi mumkin; uni har kim, tijoriy maqsadda ham ishlatishi mumkin.\n"
    "• Loyiha ovozingizni ovoz sintezi yoki nusxalash uchun ishlatmaydi va to'plam foydalanuvchilaridan ham "
    "buni talab qiladi, lekin ochiq to'plamni boshqalar qanday ishlatishini to'liq nazorat qila olmaydi.\n"
    "• Istalgan vaqtda /ochirish bilan rozilikni qaytarib olishingiz mumkin.\n\n"
    "To'liq matn (o'qib chiqing): /rozilik"
)

BTN_AGREE = "✅ Roziman"
BTN_DECLINE = "❌ Rozi emasman"

DECLINED = "Tushunarli. Fikringiz o'zgarsa, /start ni bosing."
NEED_CONSENT = "Avval roziligingiz kerak (yoki rozilik matni yangilangan): /start"

ASK_PROFILE = {
    "region": "Qaysi viloyatdansiz? (sheva va talaffuzni hisobga olish uchun)",
    "age_group": "Yosh guruhingiz:",
    "gender": "Jinsingiz:",
}

PROFILE_OPTIONS = {
    "region": [
        "Toshkent shahri",
        "Toshkent viloyati",
        "Andijon",
        "Farg'ona",
        "Namangan",
        "Samarqand",
        "Buxoro",
        "Navoiy",
        "Qashqadaryo",
        "Surxondaryo",
        "Jizzax",
        "Sirdaryo",
        "Xorazm",
        "Qoraqalpog'iston",
        "Boshqa",
    ],
    "age_group": ["18–25", "26–40", "41–60", "60+"],
    "gender": ["Erkak", "Ayol", "Aytmayman"],
}

RULES = (
    "<b>Qoidalar:</b>\n"
    "• Tabiiy gapiring, odatdagidek. Xato qilsangiz ham davom eting.\n"
    "• Ism-familiya, manzil, telefon yoki karta raqamini <b>aytmang</b>.\n"
    "• Imkon bo'lsa, tinchroq joyda gapiring (lekin shovqinli joy ham bo'ladi).\n"
    "• Savol yoqmasa — /keyingi."
)

QUESTION = "🎙 <b>Savol:</b>\n{text}\n\nOvozli xabar bilan javob bering."
THANKS = "Rahmat! Bugun {count} ta javob yozdingiz. Keyingi savol:"
TOO_SHORT = "Juda qisqa. Iltimos, kamida {min} soniya gapiring."
TOO_LONG = "Juda uzun. Iltimos, {max} soniyadan qisqaroq javob bering."
SEND_VOICE = "Iltimos, javobni <b>ovozli xabar</b> bilan yuboring 🎙"
STATS = "Sizning hissangiz: {count} ta yozuv, {minutes:.1f} daqiqa.\nHammasi bo'lib: {total_count} ta yozuv, {total_hours:.1f} soat."
DELETE_CONFIRM = "Barcha yozuvlaringiz va ma'lumotlaringiz o'chiriladi. Ishonchingiz komilmi?"
BTN_DELETE = "🗑 Ha, o'chirish"
BTN_CANCEL = "Bekor qilish"
DELETED = "{count} ta yozuvingiz o'chirildi. Qaytmoqchi bo'lsangiz — /start."
CANCELLED = "Bekor qilindi."
HELP = (
    "/start — boshlash\n"
    "/keyingi — boshqa savol\n"
    "/statistika — hissangiz\n"
    "/rozilik — rozilik matni\n"
    "/ochirish — yozuvlaringizni o'chirish"
)
