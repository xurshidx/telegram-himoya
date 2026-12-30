# Telegram himoya boti: loyiha va reja (v1.1)

**Maqsad:** odamlarni Telegram'dagi APK, soxta havola va "Mama" kabi soxta nomlardan bepul himoya qilish. Hech kimning ma'lumoti yig'ilmaydi.

## Yondashuv
- **Tanlandi: A.** Akkauntga ulanadigan (Business) bot. Telefonga hech narsa o'rnatilmaydi.
- Rad etildi: B. Akkauntga to'liq kiradigan dastur (server buzilsa akkauntlar ketadi).
- Keyinga qoldi: C. Android ilova.

## Qoidalar
| Kim yozdi | APK / xavfli fayl | Havola |
|---|---|---|
| Notanish | o'chiradi | o'chiradi |
| Tanish, 3 soatdan beri javob yozilmagan | o'chiradi | o'chiradi |
| Tanish, 3 soat ichida javob yozilgan | qoldiradi, ogohlantiradi | faqat shubhalisida ogohlantiradi |

- Aniq firibgarlik (qora ro'yxat, "tekin Premium" + begona havola, 2 ta va undan ko'p yashirin harfli so'z + begona havola) har doim o'chadi.
- Mashhur saytlar (YouTube, Instagram...) havolasiga tegilmaydi, sozlamada o'zgaradi.
- Pul, karta yoki kod so'rovi: ogohlantirish, bitta chatda 12 soatda 1 marta.
- Soxta nom (profil nomi va @username; kontakt nomi emas): faqat notanishda, 1 marta ogohlantirish.
- Birinchi 2 kun (o'rganish): hech narsa o'chirilmaydi, faqat ogohlantiradi. Foydalanuvchi javob yozganlar "tanish" bo'ladi.
- Keyin "tanish" bo'lish yo'li: foydalanuvchi o'zi birinchi yozsa yoki "Ishonaman"ni bossa. Notanishga shunchaki javob yozish yetmaydi.
- Avtomatik javoblar "javob yozdi" deb hisoblanmaydi.

## Maxfiylik
Xabar matni, ism, telefon saqlanmaydi va logga yozilmaydi. Bazada: HMAC qilingan raqamlar, vaqtlar, belgilar, ulanish ID. Bot uzilsa hammasi o'chadi.

## Fayllar
- `himoya/text.py`: harflarni bir xillashtirish, yashirin harfni topish
- `himoya/rules.py`: tahlil va qaror (Telegram'siz, sof mantiq)
- `himoya/store.py`: SQLite
- `himoya/messages.py`: o'zbekcha matnlar
- `himoya/bot.py`: Telegram bilan ishlash

## Keyingi versiyalar
v2: guruh himoyasi, oila rejimi, qisqa havola ichini ko'rish, APK tahlili. v3: Android ilova.
