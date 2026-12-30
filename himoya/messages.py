"""Botning o'zbekcha matnlari."""
START = """🛡 <b>Telegram himoya boti</b>
Soxta havola, APK va firibgarlardan bepul himoya.

🔎 <b>Tekshirish:</b> shubhali xabarni menga forward qiling. Hech narsa ulash shart emas.

🛡 <b>Doimiy himoya:</b> xavfli xabarni o'zim topib o'chiraman. Pastdagi tugmani bosing, 1 daqiqa vaqt oladi.

🔒 Xabarlaringiz saqlanmaydi. Ishonmasangiz, tekshiring: /ishonch"""
START_ON = "\n\n✅ <b>Himoyangiz yoqilgan.</b>"

CONNECT = """🛡 <b>Himoyani yoqish</b>
Tepadagi 4 ta rasmga qarab bajaring:

<b>1.</b> Birinchi tugmani bosing: bot nomi nusxalanadi.
<b>2.</b> Ikkinchi tugmani bosing: Telegram sozlamasi ochiladi.
<b>3.</b> Ochilgan oynada <b>pastga suring</b> va shuni bosing:
     🇷🇺 <b>Автоматизация чатов</b>
     🇬🇧 <b>Chat Automation</b>
<b>4.</b> Bo'sh joyga nusxalangan nomni qo'ying (barmoqni bosib turing → Вставить / Paste) va <b>qo'shing</b>.
<b>5.</b> <b>Hamma shaxsiy chatlar</b> tanlansin. Ruxsatlardan faqat <b>xabarlarni o'chirish</b> kerak.

Tayyor bo'lsa, o'zim sizga "Himoya yoqildi" deb yozaman.

❓ Bo'lim yo'q bo'lsa, Telegram'ni yangilang. Ruxsatni Telegram qoidasi bo'yicha faqat siz bera olasiz, bot o'zi ololmaydi."""
B_PROOF = "🔍 Botga ishonsa bo'ladimi?"
PROOF = """🔍 <b>Botni o'zingiz tekshiring</b>

{rights}

{stored}

<b>So'zimga ishonmang, Telegram'dan ko'ring:</b>
Sozlamalar → Автоматизация чатов. U yerda botga berilgan ruxsatlar turadi. Yoqilmagan ruxsatni bot ishlata olmaydi, buni Telegram nazorat qiladi.

<b>Kod ochiq:</b> github.com/xurshidx/telegram-himoya
Dasturchi tanishingiz o'qib, bot nima qilishini tekshira oladi.

<b>Ochiq aytamiz:</b> ulangan bot yangi xabarlaringizni <b>o'qiy oladi</b>, aks holda xavfni topa olmaydi. Buni istamasangiz, ulamang: shubhali xabarni forward qilib tekshirish ulashsiz ham ishlaydi.

<b>Bot hech qachon so'ramaydi:</b> SMS kod, parol, karta raqami, pul. So'rasa, bu soxta bot.
<b>To'xtatish:</b> botni o'sha sozlamadan uzing, yozuvlaringiz bazadan o'chadi."""
RIGHTS_NONE = "<b>Ruxsatlar:</b> bot akkauntingizga ulanmagan. Chatlaringizni ko'rmaydi va hech narsaga tega olmaydi."
RIGHTS_HEAD = "<b>Siz bergan ruxsatlar</b> (hozir Telegram'dan olindi):"
RIGHTS_EXTRA = "❗️ Bu bot uchun faqat o'chirish ruxsati yetadi. Ortiqcha yoqilganlarini Telegram sozlamasidan o'chirib qo'ying."
STORED_NONE = "<b>Siz haqingizda saqlangan:</b> hech narsa."
STORED = ("<b>Siz haqingizda saqlangan:</b>\n• shifrlangan chat raqamlari: {chats} ta\n• shundan tanish deb belgilangan: {known} ta\n"
          "• ulangan sana: {since}\n• saqlangan xabar matni, ism, telefon: <b>0</b>")
# (Telegram ruxsati, nomi, botga kerakmi)
RIGHTS = [("can_delete_all_messages", "Xabarlarni o'chirish", True), ("can_reply", "Sizning nomingizdan yozish", False),
          ("can_read_messages", "Xabarni o'qilgan deb belgilash", False), ("can_edit_name", "Ismni o'zgartirish", False),
          ("can_edit_bio", "Bio'ni o'zgartirish", False), ("can_edit_username", "Username'ni o'zgartirish", False),
          ("can_edit_profile_photo", "Profil rasmini o'zgartirish", False), ("can_manage_stories", "Story joylash", False),
          ("can_transfer_stars", "Yulduzlarni o'tkazish", False), ("can_transfer_and_upgrade_gifts", "Sovg'alarni o'tkazish", False)]
B_CONNECT = "🛡 Himoyani yoqish"
B_CHECK = "🔎 Xabarni tekshirish"
B_STOLEN = "🚨 Akkauntim o'g'irlandi"
B_COPY = "1️⃣ Bot nomini nusxalash"
B_OPEN = "2️⃣ Sozlamani ochish"
B_STATUS = "✅ Ulandimi? Tekshirish"
HOW_CHECK = "🔎 Shubhali xabarni shu yerga forward qiling yoki havolani yuboring. Uni o'zingiz ochmang."
NOT_YET = "Hali ulanmagan. 3-qadamdan davom eting."
IS_ON = "Ulangan! Himoya ishlayapti."

COMMANDS = [("start", "Boshlash"), ("ulash", "Himoyani yoqish"), ("ishonch", "Botni tekshirish"), ("yordam", "Akkauntim o'g'irlandi"),
            ("sozlama", "Sozlamalar"), ("maxfiylik", "Maxfiylik"), ("ochirish", "Ma'lumotimni o'chirish")]
ABOUT = "Soxta havola, APK va firibgarlardan bepul himoya. Xabarlaringiz saqlanmaydi."
DESCRIPTION = """🛡 Telegram'dagi firibgarlardan bepul himoya

• Shubhali xabarni forward qiling, xavfli yoki yo'qligini aytaman
• Himoyani yoqsangiz, soxta havola va APK'ni o'zim o'chiraman
• Akkauntingiz o'g'irlansa, qadamma-qadam yordam beraman

Xabarlaringiz saqlanmaydi. Boshlash uchun START ni bosing."""

PRIVACY = """🔒 <b>Maxfiylik</b>

Botni ulasangiz, u shaxsiy chatlaringizga keladigan yangi xabarlarni <b>o'qiydi</b>. Aks holda xavfni topa olmaydi.

<b>Saqlanmaydi:</b> xabar matni, fayl, ism, telefon raqam.
<b>Saqlanadi:</b> shifrlangan chat raqami, oxirgi javobingiz vaqti, "Ishonaman" belgisi, ulanish raqami va sozlamangiz.
<b>"Xavfli" tugmasi:</b> bossangiz, faqat havola manzili tekshiruvga boradi. Kim yuborgani ko'rsatilmaydi.

Ma'lumotni o'chirish: botni Telegram sozlamasidan uzing yoki /ochirish ni bosing."""

CONNECTED = """✅ <b>Himoya yoqildi</b>

Birinchi 2 kun faqat <b>ogohlantiraman</b>, hech narsani o'chirmayman. Bu vaqtda siz javob yozgan odamlarni tanish deb belgilayman.

Keyin:
• notanishdan kelgan havola va APK o'chadi
• {hours} soatdan beri javob yozmagan tanishingizdan kelgani ham o'chadi
• YouTube, Instagram kabi mashhur saytlar havolasiga tegmayman (/sozlama)
• gaplashib turgan tanishingizniki qoladi, xavfli bo'lsa ogohlantiraman

⚠️ Bot guruhlarda va maxfiy chatlarda ishlamaydi. 100% himoya yo'q: kod va parolni hech kimga bermang."""
NO_RIGHT = "\n\n❗️ <b>Xabar o'chirish ruxsati berilmagan.</b> Hozircha faqat ogohlantira olaman. Ruxsatni Telegram sozlamasidagi bot sahifasidan yoqing."
DISCONNECTED = "Himoya o'chirildi. Siz haqingizdagi barcha yozuvlar bazadan o'chirildi."
NOT_CONNECTED = "Bot hali akkauntingizga ulanmagan. Ulash: /ulash"
FORGOT = "Yozuvlaringiz o'chirildi va himoya to'xtadi. Botni Telegram sozlamasidan ham uzib qo'ying. Qayta yoqish uchun botni uzib, yana ulang."
SETTINGS = "⚙️ <b>Sozlamalar</b>\n\nTanishingizga javob yozganingizdan keyin necha soat \"gaplashib turibmiz\" deb hisoblansin?\n\nMashhur saytlar: YouTube, Instagram, Google va shu kabi saytlarning havolasi."

HELP_STEPS = [
    """🚨 <b>1-qadam. Bank kartangizni bloklang</b>
APK o'rnatgan yoki karta ma'lumotini kiritgan bo'lsangiz, darhol bankka qo'ng'iroq qiling. Raqam karta orqasida yoki bankning rasmiy saytida bor.
APK o'rnatgan bo'lsangiz, avval telefonning internetini o'chiring va qo'ng'iroqni <b>boshqa telefondan</b> qiling.""",
    """🚨 <b>2-qadam. Begona qurilmani chiqaring</b>
Telegram → Sozlamalar → Qurilmalar → <b>Boshqa barcha seanslarni tugatish</b>.
Yangi kirgan bo'lsangiz, Telegram buni darhol qilishga ruxsat bermasligi mumkin. Unda eskiroq qurilmangizdan qiling.
Akkauntdan chiqib ketgan bo'lsangiz, o'z raqamingiz bilan darhol qayta kiring.""",
    """🚨 <b>3-qadam. Parol qo'ying</b>
Telegram → Sozlamalar → Maxfiylik → <b>Ikki bosqichli tekshiruv</b>. Yangi parol va tiklash uchun email kiriting.
SMS kod va parolni hech kimga aytmang, "Telegram xodimi" so'rasa ham.""",
    """🚨 <b>4-qadam. Zararli ilovani o'chiring</b>
Telefon sozlamasi → Ilovalar: oxirgi o'rnatilgan notanish ilovani o'chiring. O'chmasa, telefonni ustaga ko'rsating.
"Noma'lum ilovalarni o'rnatish" ruxsatini Telegram va brauzer uchun o'chiring.""",
    """🚨 <b>5-qadam. Tanishlaringizni ogohlantiring</b>
Quyidagi matnni nusxalab yuboring:

<code>Diqqat! Telegram akkauntim o'g'irlangan edi. Mening nomimdan kelgan havola yoki faylni ochmang, pul yubormang. Shubha bo'lsa, menga telefon qiling.</code>

Pul yo'qotgan bo'lsangiz, yozishmalarni o'chirmang, skrinshot qiling va ichki ishlar organiga (102) murojaat qiling.""",
]

VERDICT = {
    "danger": "🔴 <b>XAVFLI. Ochmang!</b>",
    "suspect": "🟡 <b>SHUBHALI.</b> Yuborgan odamga telefon qilib so'ramaguncha ochmang.",
    "clear": "🟢 <b>Xavf belgisi topilmadi.</b>\nBu to'liq kafolat emas: kod yoki parol so'rasa, bermang.",
}
ADMIN_ASK = """🚫 <b>{votes} kishi bu havolani xavfli dedi:</b>
<code>{key}</code>

<b>Bloklash:</b> bot uni hamma foydalanuvchida o'chiradi. {scope}
<b>Rad etish:</b> havola yaxshi, bloklanmaydi.

Bilmasangiz, hech narsa bosmang va havolani ochmang."""
SCOPE_SITE = "Bu saytning <b>hamma</b> sahifalari bloklanadi."
SCOPE_LINK = "Faqat shu bitta havola bloklanadi."
ADMIN_BLOCKED = "✅ <b>Bloklandi.</b> Endi hammada o'chiriladi:\n<code>{key}</code>"
ADMIN_REJECTED = "↩️ <b>Rad etildi.</b> Bloklanmadi:\n<code>{key}</code>"
UNSUPPORTED = "Bu xabarda tekshiradigan matn, havola yoki fayl topilmadi. Shubhali xabarni forward qiling."
ERROR_DELETE = "❗️ Xabarni o'chira olmadim. Uni o'zingiz o'chiring va ochmang."
