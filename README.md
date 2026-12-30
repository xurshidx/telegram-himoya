# Telegram himoya boti v1.6.0

Soxta havola, APK va "Mama" kabi soxta nomlardan bepul himoya. Qoidalar: `docs/REJA.md`.

**Bot:** [@uzimizgabot](https://t.me/uzimizgabot)

## Bot nima qiladi va nima qilmaydi
- Ulangan akkauntga kelgan yangi shaxsiy xabarlarni **o'qiydi**, aks holda xavfni topa olmaydi. Buni istamagan odam botni ulamasdan, xabarni forward qilib tekshira oladi.
- Faqat **xabar o'chirish** ruxsatini so'raydi. Sizning nomingizdan yozmaydi.
- Xabar matni, ism va telefon raqamni **saqlamaydi** va jurnalga yozmaydi. Bazada nima borligi: `himoya/store.py`, sinovi: `test_nothing_private_in_db`.
- Faqat Telegram serveriga ulanadi.
- SMS kod, parol, karta raqami yoki pul **so'ramaydi**.

Halol eslatma: ochiq kod botning qanday yozilganini ko'rsatadi, lekin serverda aynan shu kod ishlayotganini tashqaridan to'liq isbotlab bo'lmaydi. Istasangiz, botni o'z serveringizda ishga tushiring.

Xavfsizlik xatosini topsangiz, uni ochiq yozmang: repo sahifasidagi **Security → Report a vulnerability** orqali yuboring.

## 1. Bot ochish
1. @BotFather → `/newbot` → nom bering, tokenni nusxalang.
2. @BotFather → `/mybots` → botingiz → Bot Settings → **Business Mode → Turn on**.

## 2. Serverga o'rnatish (Ubuntu, Python 3.10+)
Boshqa dasturlardan **alohida** server tavsiya etiladi. Fayllar `/opt/telegram-himoya` ichida bo'lsin.

```bash
cd /opt/telegram-himoya
sudo apt install -y python3-venv
sudo python3 -m venv .venv
sudo .venv/bin/pip install -r requirements.txt
sudo cp .env.example /etc/himoya-bot.env
sudo chmod 600 /etc/himoya-bot.env
openssl rand -hex 32                 # chiqqan kalitni HIMOYA_SECRET ga yozing
sudo nano /etc/himoya-bot.env        # BOT_TOKEN, HIMOYA_SECRET, ADMIN_ID
sudo cp deploy/himoya-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now himoya-bot
sudo journalctl -u himoya-bot -n 30
```

Domen, port va Nginx kerak emas.

Serverda boshqa dasturlar ham bo'lsa, ularning papkasini botdan yoping:
`sudo systemctl edit himoya-bot` va `[Service]` ostiga `InaccessiblePaths=/opt/boshqa-dastur` yozing.

## 3. Haqiqiy akkauntda sinash
Telegram → Sozlamalar → Chat Automation → bot nomi → xabarlarni o'chirish ruxsati.

- [ ] Ulanganda "Himoya yoqildi" keldi
- [ ] Ikkinchi akkauntdan xabar keldi, javob yozdingiz, keyin zararsiz `test.apk` (bo'sh fayl) yuborildi: ogohlantirish chiqdi
- [ ] "O'chirish" tugmasi xabarni o'chirdi
- [ ] Kontaktni boshqa nom bilan saqlang: ogohlantirishda profil nomi chiqdimi?
- [ ] Sizni bloklagan akkauntning xabari ham o'chyaptimi?
- [ ] Botni uzganda "Himoya o'chirildi" keldi

## Buyruqlar
`/start`, `/ulash`, `/ishonch`, `/yordam`, `/sozlama`, `/maxfiylik`, `/ochirish`, `/stat` (faqat admin)

## Sinovlar
`pip install pytest pytest-asyncio && python -m pytest`
