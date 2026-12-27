# Evo Tech Academy — Telegram bot (aiogram 3)

## 1. Ishga tushirish (VS Code)
Python 3.10 yoki yangiroq kerak. Papkani VS Code'da oching (File → Open Folder), terminalda:

    python -m venv .venv
    .venv\Scripts\activate          # Windows
    source .venv/bin/activate       # Mac / Linux
    pip install -r requirements.txt

`.env.example` faylidan nusxa olib, nomini `.env` qiling va to'ldiring. So'ng:

    python main.py

## 2. .env ni to'ldirish
1. `BOT_TOKEN` — @BotFather → /newbot.
2. Botni ishga tushiring, unga `/id` yozing → raqamni `ADMIN_IDS` ga qo'ying.
3. Menejerlar guruhini yarating, botni qo'shing, guruhda `/id` yozing →
   `MANAGER_GROUP_ID` ga qo'ying (`-100...`).
4. Botni to'xtatib (Ctrl+C) qayta ishga tushiring.

Guruhdagi har bir a'zo ariza holatini o'zgartira oladi, shuning uchun unga faqat xodimlarni qo'shing.

## 3. Admin panel: /admin
| Bo'lim | Nima qiladi |
|---|---|
| Statistika | foydalanuvchilar, arizalar, holatlar, mashhur kurslar |
| Arizalar | holat bo'yicha ro'yxat va holatni o'zgartirish |
| Broadcast | hammaga yoki bitta kursga qiziqqanlarga xabar |
| Majburiy obuna | kanalni ulash, yoqish, o'chirish (bot kanalda admin bo'lsin) |
| Kurslar | qo'shish, tahrirlash, yashirish, syllabus yuklash |
| FAQ, Sahifa matnlari | savol-javob, narx, aloqa, natijalar, ochiq dars |
| Demo dars | video, fayl yoki havola yuklash |
| Excel / Sheets sinxron | arizalarni eksport qilish |

**Muhim:** kurslar va matnlar NAMUNA. Botni mijozlarga berishdan oldin `[to'ldiring]`
joylarini va kurs ma'lumotlarini admin panelda o'zgartiring.

## 4. Google Sheets (ixtiyoriy)
1. console.cloud.google.com da loyiha oching, **Google Sheets API** ni yoqing.
2. Service account yarating → Keys → JSON kalitni yuklab, `credentials.json` nomi bilan
   loyiha papkasiga qo'ying.
3. Jadval yarating va uni JSON ichidagi `client_email` manziliga **Editor** qilib ulashing.
4. Jadval havolasidagi `/d/` va `/edit` orasidagi qismni `GOOGLE_SHEET_ID` ga yozing.

Bot jadvalning birinchi varag'ini boshqaradi; «Sheets sinxron» uni qaytadan yozadi,
shuning uchun u varaqqa qo'lda izoh yozmang (boshqa varaqdan foydalaning).

## 5. Muhim eslatmalar
- Bot faqat `python main.py` ishlab turganda javob beradi. 24/7 uchun server (VPS) kerak.
- Ma'lumotlar `evotech.db` faylida. Undan vaqti-vaqti bilan nusxa oling.
- `.env` va `credentials.json` ni hech kimga bermang va GitHub'ga yuklamang.
