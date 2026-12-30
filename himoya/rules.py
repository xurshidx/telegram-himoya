"""Xavfni aniqlash va qaror qabul qilish. Telegram'ga bog'liq emas."""
import ipaddress
import re
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from urllib.parse import urlsplit

from .text import clean, fold, glyph_fold, hidden_words


class Action(Enum):
    NONE = "none"
    WARN = "warn"
    DELETE = "delete"


class Risk(IntEnum):
    SAFE = 0
    UNKNOWN = 1
    SUSPICIOUS = 2
    BLOCKED = 3


SAFE_HOSTS = {
    "youtube.com", "youtu.be", "instagram.com", "facebook.com", "tiktok.com", "google.com",
    "maps.app.goo.gl", "yandex.uz", "yandex.ru", "yandex.com", "wikipedia.org", "telegram.org",
    "apps.apple.com", "gov.uz", "kun.uz", "daryo.uz", "gazeta.uz", "olx.uz", "uzum.uz",
    "payme.uz", "click.uz",
}
# Har kim o'z sahifasini qo'ya oladigan joylar ishonchli hisoblanmaydi
UNSAFE_SUBHOSTS = {
    "sites.google.com", "docs.google.com", "drive.google.com", "forms.google.com",
    "script.google.com", "disk.yandex.ru", "disk.yandex.uz", "disk.yandex.com", "forms.yandex.ru",
    "forms.yandex.com", "translate.google.com",
}
REDIRECT_PATHS = ("/url", "/amp", "/redirect", "/l.php", "/link")
SHORTENERS = {
    "bit.ly", "tinyurl.com", "clck.ru", "is.gd", "cutt.ly", "goo.su", "t.co", "rb.gy",
    "shorturl.at", "vk.cc", "u.to", "ow.ly", "bstnd.in", "tiny.cc", "s.id", "v.gd",
    "encurtador.net", "encurtador.com.br", "shorturl.asia", "tinyurl.is", "rebrand.ly", "t.ly", "bit.do",
}
TELEGRAM_HOSTS = {"t.me", "telegram.me", "telegram.dog"}
SHARED_HOSTS = SHORTENERS | TELEGRAM_HOSTS | UNSAFE_SUBHOSTS

RISKY_EXT = {"apk", "apks", "xapk", "apkm", "exe", "scr", "bat", "cmd", "msi", "vbs", "js",
             "jar", "html", "htm", "hta", "lnk"}
ANDROID_EXT = {"apk", "apks", "xapk", "apkm"}
APK_MIME = "application/vnd.android.package-archive"

URL_RE = re.compile(
    r"(?:https?://|www\.)[^\s<>\"']+|(?<![@\w.])(?:[a-z0-9-]+\.)+"
    r"(?:com|net|org|ru|uz|in|me|io|xyz|top|site|online|shop|info|link|click|cc|ly|app|dev|pro|vip|"
    r"live|fun|space|store|website|gg|su|to|co|gl|be|kz|tk|ml|icu|club)(?:/[^\s<>\"']*)?(?![\w.@])",
    re.I)

FREE = r"(?:tekin\w*|bepul\w*|sovga\w*|free|gift|aksiya\w*|besplatn\w*|podar\w*|hadya\w*)"
STRONG_BAIT = re.compile(rf"\bpremium\w*\b.*\b{FREE}\b|\b{FREE}\b.*\bpremium\w*", re.S)
WEAK_BAIT = re.compile(
    r"\bovoz ber\w*|\bgolos(?:uy\w*|ova\w*)|\bkonkurs\w*|\btanlov\w*|\byutuq\w*|\byutib ol\w*|"
    r"\byutdingiz|\bviigral\w*|\bkompensa\w*|\bnafaqa\w*|\bsubsidiya\w*|\bjarima\w*|\bshtraf\w*|"
    r"\bsud (?:qaror|chaqiruv|xabar)\w*|\bbu senmisan|\bbu sizmi\w*|\brasmlaringiz|\beto ti\b|"
    r"\bavtohalokat\w*|\bvafot et\w*|\bpremium\w*|\bsovga\w*")
MONEY = re.compile(
    r"\b(?:pul|qarz|som|ming|million|mln)\w*\b[^.!?\n]{0,40}\b(?:ber|tashla|yubor|otkaz|jonat|kerak|tur)\w*|"
    r"\b(?:karta|plastik)\w*\b[^.!?\n]{0,30}\b(?:raqam|nomer|ber|tashla|yubor|ayt|rasm)\w*|"
    r"\b(?:sms|kod)\w*\b[^.!?\n]{0,30}\b(?:ber\b|ayt\w*|yubor\w*|tashla\w*|jonat\w*|kel(?:di|adi)\w*)|"
    r"\b(?:deneg|dengi|v dolg|zaym\w*|odolj\w*)\b|\b(?:skin|perevedi|otprav)\w*\b[^.!?\n]{0,30}\b(?:kod|na kartu)\w*")
CARD = re.compile(r"(?<!\d)(?:8600|9860|5614|6262|4\d{3}|5[1-5]\d{2})(?:[ -]?\d{4}){3}(?!\d)")

KIN = {"mama", "mamam", "mamajon", "mamulya", "ona", "onam", "onajon", "oyi", "oyim", "oyijon", "ayajon",
       "dada", "dadam", "dadajon", "papa", "papam", "ota", "otam", "otajon", "aka", "akam", "akajon",
       "opa", "opam", "opajon", "uka", "ukam", "ukajon", "singil", "singlim", "buvi", "buvim", "bobo", "bobom"}
ORG_WORDS = {"payme", "click", "uzcard", "humo", "mygov", "support", "bank", "banki"}


def split_url(url: str):
    raw = clean(url).strip().rstrip(".,;:!?)»]")
    if not re.match(r"^[a-z][a-z0-9+.-]*://", raw, re.I):
        raw = "http://" + raw
    try:
        parts = urlsplit(raw)
        return parts, (parts.hostname or "").rstrip(".").removeprefix("www.")
    except ValueError:
        return None, ""


def _under(host: str, domains: set[str]) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains)


def url_key(url: str) -> str:
    """Qora ro'yxat kaliti: umumiy saytlarda havolaning o'zi, boshqasida butun domen."""
    parts, host = split_url(url)
    if not parts or not host:
        return ""
    if _under(host, SHARED_HOSTS) or _under(host, SAFE_HOSTS):
        path = parts.path.rstrip("/")
        return host + path + (f"?{parts.query}" if parts.query else "")
    return host


def can_block(key: str) -> bool:
    """Butun mashhur sayt tasodifan bloklanmasin."""
    return bool(key) and not ("/" not in key and (_under(key, SAFE_HOSTS) or _under(key, SHARED_HOSTS)))


def check_url(url: str, shown: str = "", blocked=lambda key: False) -> tuple[Risk, str]:
    parts, host = split_url(url)
    if not parts or not host:
        return Risk.SUSPICIOUS, "havola g'alati yozilgan"
    path = parts.path.lower()
    if blocked(url_key(url)) or blocked(host):
        return Risk.BLOCKED, "bu havola firibgarlar ro'yxatida bor"
    if re.search(r"\.(?:apk|apks|xapk|apkm)$", path):
        return Risk.SUSPICIOUS, "havola telefonga ilova (APK) yuklaydi"
    shown_host = split_url(shown)[1] if URL_RE.fullmatch(shown.strip()) else ""
    if shown_host and shown_host != host:
        return Risk.SUSPICIOUS, f"yozilgani {shown_host}, aslida esa {host} ochiladi"
    if parts.username is not None:
        return Risk.SUSPICIOUS, "havolada haqiqiy manzil yashirilgan"
    if not host.isascii() or "xn--" in host:
        return Risk.SUSPICIOUS, "sayt manzilida yashirin harflar bor"
    try:
        ipaddress.ip_address(host)
        return Risk.SUSPICIOUS, "sayt nomi o'rniga raqamli manzil turibdi"
    except ValueError:
        pass
    if host in TELEGRAM_HOSTS:
        if path.startswith(("/+", "/joinchat")):
            return Risk.SUSPICIOUS, "yopiq kanal yoki guruhga taklif"
        if path.startswith("/giftcode/") or path == "/premium":
            return Risk.SAFE, ""
        return Risk.UNKNOWN, "Telegram kanal yoki bot havolasi"
    if _under(host, SAFE_HOSTS) and not _under(host, UNSAFE_SUBHOSTS):
        if path.startswith(REDIRECT_PATHS):
            return Risk.SUSPICIOUS, "havola boshqa saytga olib o'tadi"
        return Risk.SAFE, ""
    if re.search(r"te[l1i]e?[gq]r+a(?:m|rn)", host):
        return Risk.SUSPICIOUS, "Telegram'ga o'xshatilgan begona sayt"
    if _under(host, SHORTENERS):
        return Risk.SUSPICIOUS, "qisqartirilgan havola, qayerga olib borishi ko'rinmaydi"
    return Risk.UNKNOWN, "notanish sayt"


def risky_file(name: str | None, mime: str | None) -> str:
    """'' | 'apk' | 'file'"""
    ext = glyph_fold(name or "").strip().rsplit(".", 1)[-1].strip() if "." in (name or "") else ""
    if ext in ANDROID_EXT or mime == APK_MIME:
        return "apk"
    return "file" if ext in RISKY_EXT else ""


def fake_name(display: str, username: str | None = None) -> str:
    """Odam o'z profiliga qo'ygan nom qarindosh yoki tashkilotga o'xshasa, turini qaytaradi."""
    for value in (display, username or ""):
        words = re.findall(r"[a-z]+", fold(value))
        if not words:
            continue
        if words[0] in KIN and (len(words) == 1 or (len(words) == 2 and (len(words[1]) <= 2 or words[1] in KIN))):
            return "kin"
        if any("telegram" in w or w in ORG_WORDS or w.endswith("bank") for w in words):
            return "org"
    return ""


@dataclass
class Report:
    links: list[tuple[str, Risk, str]] = field(default_factory=list)
    file: str = ""
    hidden: int = 0
    strong_bait: bool = False
    weak_bait: bool = False
    money: bool = False

    @property
    def worst(self) -> Risk:
        return max((r for _, r, _ in self.links), default=Risk.SAFE)

    @property
    def fraud(self) -> bool:
        """Aniq firibgarlik: suhbat ichida ham o'chiriladi."""
        payload = self.worst >= Risk.UNKNOWN or bool(self.file)
        return self.worst == Risk.BLOCKED or (
            payload and (self.strong_bait or self.hidden >= 2 or (self.hidden and self.weak_bait)))

    @property
    def suspicious(self) -> bool:
        return self.worst >= Risk.SUSPICIOUS or (
            self.worst == Risk.UNKNOWN and (self.weak_bait or self.hidden > 0))

    def reasons(self) -> list[str]:
        out = []
        if self.file == "apk":
            out.append("APK fayl: telefonga ilova o'rnatadi, bank SMS'larini o'g'irlashi mumkin")
        elif self.file:
            out.append("ochilganda zarar yetkazishi mumkin bo'lgan fayl")
        for _, risk, why in self.links:
            if risk > Risk.SAFE and why not in out:
                out.append(why)
        if self.hidden:
            out.append("so'zlar ichiga boshqa alifbodagi o'xshash harflar yashirilgan")
        if self.strong_bait:
            out.append("\"tekin Premium\" firibgarlarning eng ko'p ishlatadigan va'dasi")
        elif self.weak_bait and (self.links or self.file):
            out.append("yutuq, ovoz berish yoki shoshiltirish bilan qiziqtirmoqda")
        if self.money:
            out.append("pul, karta yoki kod so'ralmoqda")
        return out


def find_urls(text: str) -> list[str]:
    return [m.group() for m in URL_RE.finditer(clean(text))]


def analyze(text: str = "", urls: list[tuple[str, str]] = (), file_name: str | None = None,
            mime: str | None = None, blocked=lambda key: False, scan: bool = True) -> Report:
    """urls: (haqiqiy manzil, ekranda ko'ringan matn) juftliklari.
    scan=False: faqat Telegram o'zi havola deb belgilagan manzillar olinadi."""
    pairs = {u: shown for u, shown in urls}
    known = {split_url(u)[1] + (split_url(u)[0].path if split_url(u)[0] else "") for u in pairs}
    for u in find_urls(text) if scan else ():
        parts, host = split_url(u)
        # Ko'ringan matn ichidagi manzil alohida havola emas
        if parts and host + parts.path not in known and u not in " ".join(pairs.values()):
            pairs.setdefault(u, u)
    body = URL_RE.sub(" ", clean(text))
    low = fold(body)
    return Report(
        links=[(u, *check_url(u, shown, blocked)) for u, shown in pairs.items()],
        file=risky_file(file_name, mime),
        hidden=hidden_words(body),
        strong_bait=bool(STRONG_BAIT.search(low)),
        weak_bait=bool(WEAK_BAIT.search(low)),
        money=bool(MONEY.search(low) or CARD.search(body)),
    )


@dataclass
class Chat:
    known: bool = False       # tanish
    active: bool = False      # egasi yaqinda javob yozgan
    learning: bool = False    # birinchi kunlar: o'chirmaydi
    skip_safe: bool = False   # YouTube kabi mashhur saytlarga tegmaslik


def decide(r: Report, c: Chat) -> Action:
    links = [x for x in r.links if not (c.skip_safe and x[1] == Risk.SAFE)]
    if r.fraud:
        action = Action.DELETE
    elif c.known and c.active:
        action = Action.WARN if r.file or r.suspicious else Action.NONE
    else:
        action = Action.DELETE if r.file or links else Action.NONE
    if action is Action.DELETE and c.learning:
        # Oddiy mashhur havolaga o'rganish paytida ham bezovta qilmaymiz
        return Action.WARN if r.file or r.worst > Risk.SAFE else Action.NONE
    return action
