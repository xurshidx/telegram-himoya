"""Botni soxta Telegram bilan boshidan oxirigacha sinash."""
import time
import pytest
from aiogram.client.session.base import BaseSession
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Update, User, BusinessConnection, Message
from himoya.bot import build, make_bot
from himoya.store import Store, DAY

ME, FRIEND, ADMIN = 100, 200, 999
S1 = "Hоzir tekіn Prеmium berishyaptі https://bstnd.in/VboqF"


class Fake(BaseSession):
    def __init__(self): super().__init__(); self.calls = []; self.fail_delete = False; self.rights = True; self.fail_photo = False; self.extra = False
    async def close(self): pass
    async def stream_content(self, *a, **k): yield b""
    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method); n = method.__api_method__
        if n == "getMe": return User(id=1, is_bot=True, first_name="H", username="himoya_bot")
        if n == "getBusinessConnection":
            c = conn_d(self.rights); c["rights"]["can_reply"] = self.extra; return BusinessConnection.model_validate(c)
        if n == "deleteBusinessMessages" and self.fail_delete: raise TelegramBadRequest(method, "x")
        if n == "sendMediaGroup":
            if self.fail_photo: raise TelegramBadRequest(method, "x")
            return [Message.model_validate({"message_id": i, "date": 0, "chat": {"id": ME, "type": "private"}, "photo": [
                {"file_id": f"F{i}", "file_unique_id": "u", "width": 1, "height": 1}]}) for i in range(4)]
        if n == "sendMessage": return Message.model_validate({"message_id": 1, "date": 0, "chat": {"id": method.chat_id, "type": "private"}})
        return True

def conn_d(rights=True, enabled=True):
    return dict(id="C", user=dict(id=ME, is_bot=False, first_name="X"), user_chat_id=ME, date=0, is_enabled=enabled, rights=dict(can_delete_all_messages=rights))
def conn(rights=True): return BusinessConnection.model_validate(conn_d(rights))


class Env:
    def __init__(self):
        self.t = time.time(); self.s = Fake(); self.uid = 0
        self.bot = make_bot("1:" + "a" * 35, session=self.s)
        self.store = Store(":memory:", "k" * 32, now=lambda: self.t)
        self.dp, self.app = build(self.bot, self.store, ADMIN)
    async def up(self, **k):
        self.uid += 1; self.s.calls.clear()
        await self.dp.feed_update(self.bot, Update.model_validate(dict(update_id=self.uid, **k)))
        return self.s.calls
    async def connect(self, rights=True, learned=True):
        self.s.rights = rights
        out = list(await self.up(business_connection=conn_d(rights)))
        if learned: self.t += 2 * DAY + 1
        return out
    async def msg(self, text=None, frm=FRIEND, name="Ali", doc=None, kind="business_message", **k):
        import re
        d = dict(message_id=7, date=0, chat=dict(id=FRIEND, type="private"), business_connection_id="C", **k)
        d["from"] = dict(id=frm, is_bot=False, first_name=name)
        if text:
            d["text"] = text
            d.setdefault("entities", [dict(type="url", offset=m.start(), length=len(m.group())) for m in re.finditer(r"https?://\S+", text)])
        if doc: d["document"] = dict(file_id="f", file_unique_id="u", file_name=doc)
        return await self.up(**{kind: d})
    async def press(self, data, who=ME):
        return await self.up(callback_query=dict(id="1", chat_instance="1", data=data, **{"from": dict(id=who, is_bot=False, first_name="X")},
            message=dict(message_id=5, date=int(self.t), chat=dict(id=who, type="private"), text="x")))
    async def direct(self, text, who=ME, **k):
        ent = [dict(type="bot_command", offset=0, length=len(text))] if text.startswith("/") else []
        return await self.up(message=dict(message_id=3, date=0, chat=dict(id=who, type="private"), text=text, entities=ent, **{"from": dict(id=who, is_bot=False, first_name="X")}, **k))

def names(c): return [x.__api_method__ for x in c]
def sent(c): return "\n".join(x.text for x in c if x.__api_method__ == "sendMessage")
def buttons(c): return [b.callback_data for x in c if getattr(x, "reply_markup", None) for row in x.reply_markup.inline_keyboard for b in row]

@pytest.fixture
def e(): return Env()


async def test_stranger_link_deleted_and_alerted(e):
    await e.connect(); c = await e.msg("qarang https://example.com/a")
    assert "deleteBusinessMessages" in names(c) and "O'chirildi" in sent(c) and "example[.]com" in sent(c)

async def test_reply_to_stranger_does_not_open_door(e):
    await e.connect(); await e.msg("Salom"); await e.msg("Salom", frm=ME)
    assert "deleteBusinessMessages" in names(await e.msg(doc="a.apk"))

async def test_active_friend_apk_kept_with_warning(e):
    await e.connect(); await e.msg("Salom", frm=ME); await e.msg("Salom")
    c = await e.msg(doc="rasm.apk")
    assert "deleteBusinessMessages" not in names(c) and "DIQQAT" in sent(c) and "telefon qilib" in sent(c)
    assert await e.msg("https://example.com") == []

async def test_silent_friend_after_3h(e):
    await e.connect(); await e.msg("Salom", frm=ME)
    e.t += 3 * 3600 - 10; assert await e.msg("https://example.com") == []
    e.t += 20; assert "deleteBusinessMessages" in names(await e.msg("https://example.com"))

async def test_fraud_deleted_even_when_active(e):
    await e.connect(); await e.msg("Salom", frm=ME); c = await e.msg(S1)
    assert "deleteBusinessMessages" in names(c) and not any(b.startswith("t:") for b in buttons(c))

async def test_learning_never_deletes_and_learns(e):
    await e.connect(learned=False); await e.msg("Salom"); await e.msg("Salom", frm=ME)
    assert "deleteBusinessMessages" not in names(await e.msg(S1))
    e.t += 3 * DAY; await e.msg("ha", frm=ME)
    assert await e.msg("https://example.com") == []

async def test_auto_reply_not_counted(e):
    await e.connect(); await e.msg("Band man", frm=ME, is_from_offline=True)
    assert "deleteBusinessMessages" in names(await e.msg("https://example.com"))

async def test_trust_button_only_by_owner(e):
    await e.connect(); b = [x for x in buttons(await e.msg("https://example.com")) if x.startswith("t:")][0]
    await e.press(b, who=555); await e.msg("ok", frm=ME)
    assert "deleteBusinessMessages" in names(await e.msg("https://example.com"))
    await e.press(b); assert await e.msg("https://example.com") == []

async def test_mama_warned_once(e):
    await e.connect(); assert "qarindosh" in sent(await e.msg("Salom bolam", name="Mama Ni"))
    assert await e.msg("Yaxshimisan", name="Mama Ni") == []

async def test_known_mama_not_warned(e):
    await e.connect(); await e.msg("Salom", frm=ME); assert await e.msg("Salom", name="Mama") == []

async def test_money_once_per_12h(e):
    await e.connect(); await e.msg("Salom", frm=ME)
    assert "telefon qilib" in sent(await e.msg("500 ming pul tashlab tur"))
    assert await e.msg("500 ming pul tashlab tur") == []

async def test_edited_message_checked(e):
    await e.connect(); await e.msg("Salom")
    assert "deleteBusinessMessages" in names(await e.msg("https://example.com", kind="edited_business_message", edit_date=5))

async def test_no_right_and_failure_warn(e):
    assert "ruxsati berilmagan" in sent(await e.connect(rights=False))
    c = await e.msg(doc="a.apk"); assert "deleteBusinessMessages" not in names(c) and "o'chira olmadim" in sent(c)
    f = Env(); await f.connect(); f.s.fail_delete = True
    assert "o'chira olmadim" in sent(await f.msg(doc="a.apk"))

async def test_delete_button(e):
    await e.connect(); await e.msg("Salom", frm=ME); b = buttons(await e.msg(doc="a.apk"))
    assert "deleteBusinessMessages" in names(await e.press(b[0]))
    assert "deleteBusinessMessages" not in names(await e.press(b[0], who=555))

async def test_disconnect_wipes(e):
    await e.connect(); await e.msg("Salom"); await e.up(business_connection=conn_d(enabled=False))
    assert e.store.db.execute("select (select count(*) from owners)+(select count(*) from chats)").fetchone()[0] == 0

async def test_nothing_private_in_db(e):
    await e.connect(); await e.msg("Maxfiy gap https://example.com", name="Alisher"); await e.msg("j", frm=ME)
    dump = "\n".join(e.store.db.iterdump())
    for x in ("Maxfiy", "Alisher", "example.com", "'200'", ",200,", "(100"): assert x not in dump

async def test_check_mode(e):
    assert "XAVFLI" in sent(await e.direct(S1)); assert "SHUBHALI" in sent(await e.direct("https://example.com"))
    assert "topilmadi" in sent(await e.direct("Salom"))

async def test_report_flow(e):
    b = [x for x in buttons(await e.direct("https://evil-site.top/x")) if x.startswith("r:")][0]
    c = await e.press(b); assert any(x.__api_method__ == "sendMessage" and x.chat_id == ADMIN for x in c)
    ok = [x for x in buttons(c) if x.startswith("b:")][0]
    await e.press(ok, who=555); assert not e.store.is_blocked("evil-site.top")
    await e.press(ok, who=ADMIN); assert e.store.is_blocked("evil-site.top")
    assert "XAVFLI" in sent(await e.direct("https://evil-site.top/boshqa"))

async def test_commands(e):
    for x in ("/start", "/ulash", "/ishonch", "/maxfiylik", "/yordam", "/sozlama", "/ochirish"): assert sent(await e.direct(x)), x
    assert await e.direct("/stat") == []
    assert "Ulangan" in sent(await e.direct("/stat", who=ADMIN))
    for i in range(1, 5): assert f"{i+1}-qadam" in sent(await e.press(f"h:{i}"))

async def test_settings(e):
    await e.connect(); await e.press("s:1"); await e.press("s:safe")
    o = e.store.owner(ME); assert o["hours"] == 1 and o["skip_safe"] == 0
    await e.press("s:99"); assert e.store.owner(ME)["hours"] == 1

async def test_html_in_name_and_junk_buttons(e):
    await e.connect(); assert "&lt;b&gt;" in sent(await e.msg("https://example.com", name="<b>x"))
    for x in ("", "d:abc", "h:99", "zzz", "r:none"): await e.press(x or "x")

async def test_popular_sites_open_by_default(e):
    await e.connect(); assert await e.msg("https://youtu.be/abc") == []
    assert "deleteBusinessMessages" in names(await e.msg("https://example.com"))

async def test_connect_guide_buttons(e):
    assert "c" in buttons(await e.direct("/start"))
    c = await e.press("c")
    row = [b for x in c if getattr(x, "reply_markup", None) for r in x.reply_markup.inline_keyboard for b in r]
    assert row[0].copy_text.text == "@himoya_bot" and row[1].url == "tg://settings/edit"
    assert "Hali ulanmagan" in (await e.press("u"))[-1].text
    await e.connect(); assert "Ulangan" in (await e.press("u"))[-1].text
    c = await e.direct("/start"); assert "c" not in buttons(c) and "yoqilgan" in sent(c)

def test_profile_limits():
    from himoya import messages as T
    assert len(T.ABOUT) <= 120 and len(T.DESCRIPTION) <= 512

async def test_pictures_sent_then_reused(e):
    from himoya.bot import PICTURES
    assert all(p.stat().st_size < 1_000_000 for p in PICTURES)
    c = await e.press("c"); g = [x for x in c if x.__api_method__ == "sendMediaGroup"][0]; assert len(g.media) == 4
    c = await e.press("c"); g = [x for x in c if x.__api_method__ == "sendMediaGroup"][0]; assert g.media[0].media == "F0"

async def test_guide_works_without_pictures(e):
    e.s.fail_photo = True; assert "Himoyani yoqish" in sent(await e.press("c"))

async def test_proof_is_live_and_honest(e):
    t = sent(await e.direct("/ishonch")); assert "ulanmagan" in t and "hech narsa" in t
    await e.connect(); await e.msg("Salom", frm=ME)
    c = await e.direct("/ishonch"); t = sent(c)
    assert "getBusinessConnection" in names(c) and "✅ Xabarlarni o'chirish: bor" in t and "🚫 Sizning nomingizdan yozish: yo'q" in t
    assert "raqamlari: 1 ta" in t and "o'qiy oladi" in t and "⚠️" not in t
    e.s.extra = True; assert "Ortiqcha" in sent(await e.press("p"))

async def test_admin_question_is_clear(e):
    b = [x for x in buttons(await e.direct("https://evil-site.top/x")) if x.startswith("r:")][0]
    c = await e.press(b); assert "1 kishi" in sent(c) and "evil-site[.]top" in sent(c) and "hamma</b> sahifalari" in sent(c)
    no = [x for x in buttons(c) if x.startswith("n:")][0]
    r = await e.press(no, who=ADMIN)
    assert "Rad etildi" in [x for x in r if x.__api_method__ == "editMessageText"][0].text and not e.store.is_blocked("evil-site.top")
    b = [x for x in buttons(await e.direct("https://encurtador.net/abc")) if x.startswith("r:")][0]
    assert "bitta havola" in sent(await e.press(b))
