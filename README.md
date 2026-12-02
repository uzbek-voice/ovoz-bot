# ovoz-bot

O'zbekcha **erkin (tabiiy) nutq** yig'ish uchun Telegram bot.

[uzbek-voice](https://github.com/uzbek-voice) loyihasining bir qismi. Ochiq ma'lumotlarning deyarli hammasi o'qib aytilgan nutq;
erkin suhbat, turli shevalar va oddiy telefon mikrofonidagi yozuvlar esa yetishmaydi. Bot aynan shularni yig'adi.

## Qanday ishlaydi

1. `/start` → loyiha haqida qisqa ma'lumot va **rozilik** (to'liq matn: [consent/rozilik.md](consent/rozilik.md)).
2. Viloyat, yosh guruhi, jins (sheva va talaffuz bo'yicha muvozanat uchun; "Aytmayman" ham bor).
3. Bot savol beradi ([prompts/savollar.txt](prompts/savollar.txt)), odam **ovozli xabar** bilan erkin javob beradi.
4. Javob saqlanadi va keyingi savol beriladi. Har bir odamga u hali javob bermagan va umuman eng kam javob olgan savol tushadi.

Buyruqlar: `/keyingi` (boshqa savol), `/statistika`, `/rozilik`, `/ochirish` (barcha yozuvlarni o'chirish), `/yordam`.

## Maxfiylik

* Telegram ID, ism va telefon raqami **saqlanmaydi**. O'rniga `SPEAKER_SECRET` bilan hisoblangan taxallus (HMAC) saqlanadi.
* `/ochirish` odamning barcha yozuvlari va ma'lumotlarini darhol o'chiradi.
* Yozuvlar O'zbekistondagi serverda saqlanishi kerak (`DATA_DIR`).
* Savollar shaxsiy ma'lumot so'ramaydi; botda ham "ism, manzil, telefon raqamini aytmang" deb eslatiladi.

## Litsenziya va huquqiy tomoni

| Nima | Litsenziya |
|---|---|
| Kod | MIT |
| Yig'ilgan yozuvlar va ularning matni | CC BY 4.0 (ma'lumot uchun MIT'ning ekvivalenti: har qanday, jumladan tijoriy foydalanish, faqat manbani ko'rsatish sharti bilan) |

Rozilik matni ([consent/rozilik.md](consent/rozilik.md)) "Shaxsga doir ma'lumotlar to'g'risida"gi Qonun (O'RQ-547) talablariga moslab yozilgan:
operator, maqsad, ma'lumotlar tarkibi, kimlar kirishi, ochiq e'lon va chet elga uzatish, saqlash joyi va muddati, sub'ekt huquqlari, rozilikni qaytarib olish.
Matn versiyalangan: o'zgarsa, bot hammadan qaytadan rozilik so'raydi.

### Ishga tushirishdan oldin bajarilishi shart

- [ ] `consent/rozilik.md` dagi `[TO'LDIRING ...]` joylari: operator (jismoniy yoki yuridik shaxs) nomi, manzili va aloqa uchun email. To'ldirilmaguncha bot ishga tushmaydi.
- [ ] Server O'zbekiston hududida (`DATA_DIR`). Qonunning 27¹-moddasi: O'zbekiston fuqarolarining shaxsga doir ma'lumotlari mamlakat ichidagi bazalarda yig'iladi va saqlanadi.
- [ ] Ma'lumotlar bazasini shaxsga doir ma'lumotlar bazalarining davlat reyestrida ro'yxatdan o'tkazish.
- [ ] Ichki tartib: kim ma'lumotga kira oladi, tekshiruvchi ko'ngillilardan maxfiylik majburiyati, zaxira nusxa va shifrlash.
- [ ] Ochiq to'plamni Hugging Face'da cheklangan kirish (gated) bilan e'lon qilish: yuklab oluvchi ovoz egasini aniqlashga urinmaslik va ovozni klonlamaslik shartiga rozi bo'ladi.
- [ ] Yuqoridagilarni amaldagi qonunchilik bo'yicha mutaxassis bilan yakuniy tekshirish: qonun va qoidalar o'zgarib turadi.

## Ishga tushirish

1. [@BotFather](https://t.me/BotFather) da bot yarating va token oling.
2. Sozlamalar:

   ```bash
   cp .env.example .env
   ```

   `.env` ichida `BOT_TOKEN` va `SPEAKER_SECRET` ni to'ldiring. Maxfiy kalit yaratish:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   `SPEAKER_SECRET` ni yo'qotmang va o'zgartirmang: aks holda eski yozuvchilar yangi taxallus oladi va ularning yozuvlarini o'chirib bo'lmaydi.

3. Docker bilan:

   ```bash
   docker build -t ovoz-bot .
   ```

   ```bash
   docker run -d --name ovoz-bot --env-file .env -v /srv/ovoz-data:/data ovoz-bot
   ```

   Yoki to'g'ridan-to'g'ri:

   ```bash
   pip install -e . && set -a && . ./.env && set +a && ovoz-bot
   ```

## Ma'lumotni eksport qilish

```bash
python -m ovoz_bot.export --data-dir /srv/ovoz-data --out ovoz_manifest.jsonl
```

Natija — [uzstt](https://github.com/uzbek-voice/uzstt) manifest formati: matn bo'sh (`"text": ""`), `domain: spontaneous`, viloyat va yosh guruhi bilan.
Keyin uzstt'da avtomatik belgilanadi (`uzstt.pseudolabel.agreement`) va odam tekshiradi.

## Ishlab chiqish

```bash
pip install -e '.[dev]'
```

```bash
pytest && ruff check . && ruff format --check .
```

Savollar qo'shish: `prompts/savollar.txt` ga yangi qator. Savol matni o'zgarsa, u yangi savol hisoblanadi.

---

## English

`ovoz-bot` is a Telegram bot that collects spontaneous Uzbek speech: it asks open-ended questions
and users reply with voice messages. It stores pseudonymous speaker IDs (HMAC, no Telegram IDs),
region/age/gender for balance, supports self-service deletion and exports a manifest for the
`uzstt` pseudo-labeling pipeline. Built with aiogram 3. MIT licensed.
