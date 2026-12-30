"""Bot har xil til va alifboda adashmasligi kerak."""
import pytest
from corpus import OK
from himoya.rules import *
from himoya.text import fold, hidden_words

ACTIVE = Chat(known=True, active=True)
LINK = " https://example.com/a"

@pytest.mark.parametrize("t", OK)
def test_normal_text_in_any_language(t):
    assert hidden_words(t) == 0
    assert decide(analyze(t + LINK), ACTIVE) is Action.NONE

def test_one_typo_only_warns():
    # Klaviaturani almashtirmay bitta harfni xato terish firibgarlik emas
    assert decide(analyze("Cахар олиб кел" + LINK), ACTIVE) is Action.WARN

@pytest.mark.parametrize("t", [
    "Prеmіum tеkіn", "Рremium bеpul", "Ρremium tekin", "Бесплатный Premium", "Текин Премиум", "Тeкин Прeмиум", "Free Telegram Premium",
    "Premíum bepul", "P\u200bremium tekin", "𝐏𝐫𝐞𝐦𝐢𝐮𝐦 tekin", "Premium sovğa", "Premium sovg‘a", "Премиум совға", "Премиум в подарок", "ＰＲＥＭＩＵＭ bepul"])
def test_scam_caught_in_any_script(t):
    assert decide(analyze(t + LINK), ACTIVE) is Action.DELETE

@pytest.mark.parametrize("n", ["Mama", "Мама", "Маmа", "Мama", "Μama", "𝐌𝐚𝐦𝐚", "Ма\u200bма", "Mámа"])
def test_name_in_any_script(n):
    assert fake_name(n) == "kin"

@pytest.mark.parametrize("n", ["Мамажон Каримов", "Mamatqul", "Отабек", "Otabek", "Опажон Салимова", "Акмал ака", "Мөлдір", "Αννα", "李明"])
def test_real_names_ok(n):
    assert fake_name(n) == ""
