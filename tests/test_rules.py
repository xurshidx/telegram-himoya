import pytest
from himoya.rules import *
from himoya.text import fold, has_hidden_letters

S1 = "Hоzir tekіn Prеmium berishyaptі https://bstnd.in/VboqF"
S2 = "Yаngi yilga bepul Prеmіum ochіlibdi https://bstnd.in/sziRc"
STRANGER = Chat()
SILENT = Chat(known=True)
ACTIVE = Chat(known=True, active=True)


@pytest.mark.parametrize("s", [S1, S2])
@pytest.mark.parametrize("c", [STRANGER, SILENT, ACTIVE])
def test_real_samples_deleted_everywhere(s, c):
    assert decide(analyze(s), c) is Action.DELETE

def test_learning_only_warns():
    assert decide(analyze(S1), Chat(learning=True)) is Action.WARN
    assert decide(analyze("https://youtu.be/x"), Chat(learning=True)) is Action.NONE

@pytest.mark.parametrize("c,want", [(STRANGER, Action.DELETE), (SILENT, Action.DELETE), (ACTIVE, Action.WARN)])
def test_apk(c, want):
    assert decide(analyze(file_name="rasm.apk"), c) is want

@pytest.mark.parametrize("c,want", [(STRANGER, Action.DELETE), (SILENT, Action.DELETE), (ACTIVE, Action.NONE)])
def test_plain_link(c, want):
    assert decide(analyze("mana https://example.com/a"), c) is want
    assert decide(analyze("https://youtu.be/abc"), c) is want

def test_skip_safe_setting():
    assert decide(analyze("https://youtu.be/abc"), Chat(skip_safe=True)) is Action.NONE
    assert decide(analyze("https://example.com"), Chat(skip_safe=True)) is Action.DELETE

def test_stranger_replied_is_still_stranger():
    assert decide(analyze(file_name="a.apk"), Chat(known=False, active=True)) is Action.DELETE

def test_plain_talk_untouched():
    for t in ["Salom, yaxshimisiz?", "Ertaga kelaman.Keyin gaplashamiz", "narxi 1.500.000", "a@mail.ru ga yozing"]:
        assert decide(analyze(t), STRANGER) is Action.NONE, t

@pytest.mark.parametrize("n,m,w", [("rasm.jpg.apk", None, "apk"), ("rasm.арк", None, "apk"), ("RASM.APK ", None, "apk"),
    ("x", APK_MIME, "apk"), ("a.html", None, "file"), ("hisobot.pdf", None, ""), (None, None, ""), ("foto\u202egpj.apk", None, "apk")])
def test_files(n, m, w):
    assert risky_file(n, m) == w

@pytest.mark.parametrize("w", ["Telegramга", "SMSни", "iPhoneда", "Привет", "Salom", "1С"])
def test_normal_mixing_ok(w):
    assert not has_hidden_letters(w)

@pytest.mark.parametrize("w", ["Prеmіum", "Маmа", "Тeлеграм"])
def test_hidden(w):
    assert has_hidden_letters(w)

@pytest.mark.parametrize("n,u,w", [("Mama", None, "kin"), ("Mama Ni", None, "kin"), ("Mama ❤️", None, "kin"), ("Мама", None, "kin"),
    ("Маmа", None, "kin"), ("Dada", None, "kin"), ("Dilnoza", "mama_123", "kin"), ("Telegram Support", None, "org"), ("Bank xizmati", None, "org"),
    ("Kapitalbank", None, "org"), ("Akmal", None, ""), ("Akaxon", None, ""), ("Ali aka", None, ""), ("Mamadali", None, ""), ("Opaxon Karimova", None, ""), ("", None, "")])
def test_names(n, u, w):
    assert fake_name(n, u) == w

@pytest.mark.parametrize("u,w", [("https://telegram-premium.top/x", Risk.SUSPICIOUS), ("https://t.me/+abc", Risk.SUSPICIOUS), ("t.me/kanal", Risk.UNKNOWN),
    ("https://google.com/url?q=http://evil.top", Risk.SUSPICIOUS), ("https://sites.google.com/view/x", Risk.UNKNOWN), ("https://youtube.com@evil.top/", Risk.SUSPICIOUS),
    ("https://evilyoutube.com", Risk.UNKNOWN), ("http://1.2.3.4/a", Risk.SUSPICIOUS), ("https://x.uz/app.apk", Risk.SUSPICIOUS), ("https://tеlegram.org", Risk.SUSPICIOUS),
    ("https://my.gov.uz", Risk.SAFE), ("http://[bad", Risk.SUSPICIOUS), ("https://t.me/giftcode/abc", Risk.SAFE)])
def test_urls(u, w):
    assert check_url(u)[0] == w

def test_text_link_mismatch():
    r = analyze("https://t.me/premium", [("https://evil.top/a", "https://t.me/premium")])
    assert len(r.links) == 1 and r.suspicious

def test_blocklist():
    r = analyze("https://evil.top/abc", blocked=lambda k: k == "evil.top")
    assert decide(r, ACTIVE) is Action.DELETE
    assert not can_block("youtube.com") and not can_block("bit.ly") and can_block("bit.ly/a") and can_block("evil.top")

@pytest.mark.parametrize("t", ["Iltimos 500 ming pul tashlab turing", "SMS kod keldi, aytib yuboring", "Карта рақамингизни юборинг", "8600 1234 5678 9012", "Ertagacha qarz berib turing", "Менга 200 минг сўм керак"])
def test_money(t):
    assert analyze(t).money

@pytest.mark.parametrize("t", ["Salom qalaysiz", "Bugun kel", "Pulemyot filmi zo'r ekan"])
def test_not_money(t):
    assert not analyze(t).money
