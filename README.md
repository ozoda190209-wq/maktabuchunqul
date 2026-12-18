# Maktab yordamchisi — Telegram bot

## 1. Kerakli dastur
Python 3.10 yoki undan yangi versiya va Visual Studio Code.

## 2. O‘rnatish
VS Code'da shu papkani oching. Terminalni ochib yozing:

```bash
pip install aiogram
```

Tekshirish:
```bash
pip show aiogram
```
Versiya 3.x bo‘lishi kerak.

## 3. Token va admin ID
`config.py` faylini oching:
- `TOKEN` o‘rniga BotFather bergan tokenni kiriting.
- `ADMIN_ID` o‘rniga o‘z Telegram ID raqamingizni kiriting.

Tokenni hech kimga yubormang. GitHubga `config.py` ni yuklamang.

## 4. Botni ishga tushirish
Terminalda:
```bash
python bot.py
```
Terminalda `Bot ishga tushdi...` chiqadi. Telegramda botingizga `/start` yuboring.

## 5. Admin buyruqlari
- `/statistika`
- `/vazifa Matematika: 45-misol`
- `/tozala`
- `/elon Ertaga dars soat 8:00 da boshlanadi`

## 6. Eslatma
Telefon raqamini yuborish tugmasi Telegram mobil ilovasida yaxshiroq ishlaydi.
Dars jadvalidagi fanlar namunaviy — ularni o‘z maktabingiz jadvaliga moslab `matnlar.py` ichidagi `JADVAL` ro‘yxatidan o‘zgartiring.
