"""Matnni bir xil ko'rinishga keltirish va yashirin (aralash) harflarni topish."""
import re
import unicodedata

# Ko'rinishi bir xil harflar: kirill -> lotin
GLYPH = dict(zip("аеорсухіјѕһԁкмтвн", "aeopcyxijshdkmtbh"))
# Kichik holatda lotinga haqiqatan o'xshaydiganlari (aralashganini aniqlash uchun)
LOOKALIKE = set("аеорсухіјѕһԁ")
UPPER_ONLY = set("КМТВН")  # faqat bosh harfda o'xshaydi
# Grekcha o'xshash harflar
GREEK = dict(zip("οαρειικντυχηβζμ", "oapeiikvtyxhbzm"))
GREEK_LOOK = set("οαριυνκΑΒΕΖΗΙΚΜΝΟΡΤΥΧ")
# O'zbek va rus yozuvida yo'q harflar: lotin so'z oxirida ham shubhali
RARE = set("іјѕһԁ")
GLYPH |= GREEK
LATIN_TO_CYR = {v: k for k, v in GLYPH.items() if v in "aeopcyx" and k in LOOKALIKE}

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "j",
    "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "x", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "", "ы": "i", "ь": "", "э": "e", "ю": "yu",
    "я": "ya", "ў": "o", "қ": "q", "ғ": "g", "ҳ": "h", "і": "i",
    "ә": "a", "ө": "o", "ү": "u", "ұ": "u", "ң": "n", "һ": "h", "ї": "i", "є": "e", "ӣ": "i", "ӯ": "u", "ҷ": "j",
    "ş": "sh", "ç": "ch", "ğ": "g", "õ": "o", "ı": "i",
}
APOSTROPHES = "'`´‘’ʻʼʹ′"
WORD = re.compile(r"[^\W\d_]+")


def _other(c: str) -> bool:
    """Kirill yoki grek harfi."""
    return "\u0400" <= c <= "\u052f" or "\u0370" <= c <= "\u03ff"


def _lat(c: str) -> bool:
    return c.isascii() and c.isalpha()


def clean(text: str) -> str:
    """Ko'rinmas belgilarni olib tashlaydi, bezakli harflarni oddiyga o'tkazadi."""
    text = unicodedata.normalize("NFKC", text or "")
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return text.translate({ord(a): None for a in APOSTROPHES})


def _kind(word: str) -> str:
    other = [c for c in word if _other(c)]
    lat = [c for c in word if _lat(c)]
    if not other:
        return "plain"
    if not lat:
        return "other"
    if all(c.lower() in LOOKALIKE or c in UPPER_ONLY or c in GREEK_LOOK for c in other):
        return "fake_latin"      # Prеmіum
    if all(c.lower() in LATIN_TO_CYR for c in lat):
        return "fake_cyr"        # Тeлeграм
    return "mixed_ok"            # "Telegramга", "SMSни": oddiy yozuv


def _is_hidden(word: str) -> bool:
    kind = _kind(word)
    if kind == "fake_latin":
        # "WhatsAppа", "Clickа": lotin so'zga qo'shimcha qo'shilgan, bu oddiy yozuv
        stem = word.rstrip("".join(c for c in set(word) if _other(c)))
        suffix = word[len(stem):]
        if len(stem) >= 2 and all(_lat(c) for c in stem) and not (set(suffix.lower()) & RARE):
            return False
    return kind in ("fake_latin", "fake_cyr")


def hidden_words(text: str) -> int:
    """Ichiga boshqa alifbodagi o'xshash harf yashirilgan so'zlar soni."""
    return sum(_is_hidden(w) for w in WORD.findall(clean(text)))


def has_hidden_letters(text: str) -> bool:
    return hidden_words(text) > 0


def _fold_word(match: re.Match) -> str:
    word = match.group()
    kind, low = _kind(word), word.lower()
    if kind == "fake_latin":
        return _strip_marks("".join(GLYPH.get(c, c) for c in low))
    if kind == "fake_cyr":
        low = "".join(LATIN_TO_CYR.get(c, c) for c in low)
    return _strip_marks("".join(TRANSLIT.get(c, c) for c in low))


def _strip_marks(word: str) -> str:
    """Premíum -> premium"""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def fold(text: str) -> str:
    """Lotin, kirill va aralash yozuvni bitta oddiy lotin ko'rinishiga o'tkazadi."""
    return WORD.sub(_fold_word, clean(text))


def glyph_fold(text: str) -> str:
    """Fayl nomi uchun: harfni tovushiga emas, ko'rinishiga qarab o'giradi (.арк -> .apk)."""
    low = clean(text).lower().replace("п", "p")
    return "".join(GLYPH.get(c, c) for c in low)
