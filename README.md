# ovoz-bot

Ovozli xabarni **o'zbekcha matnga** o'giruvchi Telegram bot. Ochiq, bepul va **hech narsa saqlamaydi**.

[uzbek-voice](https://github.com/uzbek-voice) loyihasining bir qismi.

## Qanday ishlaydi

1. Foydalanuvchi ovozli xabar yoki audio fayl yuboradi.
2. Bot audioni vaqtinchalik faylga yuklaydi va matnga o'giradi.
3. Matnni javob qilib yuboradi va audioni **darhol o'chiradi** (xato bo'lsa ham).

Buyruqlar: `/start`, `/yordam`. Ovoz 5 daqiqagacha (`MAX_SECONDS`), fayl 20 MB gacha (Telegram cheklovi).

## Nima saqlanmaydi

| | |
|---|---|
| Audio | Faqat matnga o'girish vaqtida vaqtinchalik faylda turadi, keyin o'chiriladi |
| Matn | Faqat foydalanuvchiga yuboriladi |
| Foydalanuvchi ma'lumotlari | Yo'q: ID, ism, telefon raqami yozilmaydi; bazaning o'zi yo'q |
| Loglar | Faqat audio uzunligi va ishlov vaqti |

Bu kafolat testlar bilan tekshiriladi ([tests/test_transcriber.py](tests/test_transcriber.py)): vaqtinchalik fayl muvaffaqiyatda ham, xatoda ham o'chiriladi.
Docker'da `--tmpfs /tmp` bilan ishga tushirsangiz, audio diskka umuman tushmaydi.

Ovozli xabarning o'zi foydalanuvchining Telegram chatida qoladi. Bu Telegram'ga bog'liq, botga emas.

## STT backend

| `STT_BACKEND` | Nima |
|---|---|
| `gigaam` (standart) | [GigaAM-Multilingual-v2](https://huggingface.co/ai-sage/GigaAM-Multilingual-v2) (MIT) shu serverning o'zida ishlaydi |
| `http` | Tashqi STT server, OpenAI uslubidagi `/v1/audio/transcriptions` (masalan, keyinchalik [uzstt](https://github.com/uzbek-voice/uzstt) serveri) |

Hozircha GigaAM-v2. O'zimizning uzstt modelimiz tayyor bo'lgach, unga `STT_BACKEND=http` bilan yoki model nomini almashtirib o'tiladi.

## Ishga tushirish

1. [@BotFather](https://t.me/BotFather) da bot yarating va token oling.
2. Sozlamalar:

   ```bash
   cp .env.example .env
   ```

   `.env` ichida `BOT_TOKEN` ni to'ldiring.

3. Docker bilan:

   ```bash
   docker build -t ovoz-bot .
   ```

   ```bash
   docker run -d --name ovoz-bot --env-file .env --tmpfs /tmp -v ovoz-models:/models ovoz-bot
   ```

   Birinchi ishga tushishda model (~3 GB) yuklab olinadi va `ovoz-models` ga keshlanadi.

   Yoki to'g'ridan-to'g'ri (ffmpeg o'rnatilgan bo'lishi kerak):

   ```bash
   pip install -e '.[gigaam]' && set -a && . ./.env && set +a && ovoz-bot
   ```

**Server talablari (GigaAM, CPU):** kamida 8 GB RAM (model ~0.8 mlrd parametr). GPU bo'lsa ancha tez ishlaydi. Bir vaqtda nechta audio ishlanishini `MAX_CONCURRENCY` belgilaydi.

## Hali tekshirilmagan

* Haqiqiy Telegram va GigaAM modeli bilan sinov (bot mantig'i va maxfiylik testlari soxta backend bilan o'tadi).
* GigaAM'da o'zbek tili uchun aniq til tegi hujjatlarda ko'rsatilmagan, standart qiymat — `auto`.
* 25 soniyadan uzun audio GigaAM'ning `transcribe_longform` metodi orqali ishlanadi (agar model bu metodni taqdim etsa); bu hali real audioda sinalmagan.

## Ishlab chiqish

```bash
pip install -e '.[dev]'
```

```bash
pytest && ruff check . && ruff format --check .
```

## Litsenziya

MIT

---

## English

`ovoz-bot` is a Telegram bot that turns Uzbek voice messages into text. It stores nothing: audio
lives in a temporary file only while it is transcribed and is deleted right after (also on errors);
there is no database and logs contain only durations. The STT engine is GigaAM-Multilingual-v2
(MIT) running locally, or any OpenAI-compatible `/v1/audio/transcriptions` server. MIT licensed.
