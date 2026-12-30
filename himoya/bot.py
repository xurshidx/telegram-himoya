"""Telegram bilan ishlash qismi."""
import asyncio
import logging
import os
import secrets
from collections import OrderedDict
from html import escape
from pathlib import Path

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter
from aiogram.filters import Command, CommandStart
from aiogram.types import BotCommand, BusinessConnection, CallbackQuery, CopyTextButton, \
    FSInputFile, InlineKeyboardButton as Btn, InlineKeyboardMarkup, InputMediaPhoto, LinkPreviewOptions, Message

from . import messages as T
from .rules import Action, Chat, Report, Risk, analyze, can_block, decide, fake_name, split_url, url_key
from .store import DAY, Store

log = logging.getLogger("himoya")
LEARNING = 2 * DAY
MONEY_PAUSE = DAY // 2
TELEGRAM_ID = 777000
HOURS = (1, 2, 3, 6)
PICTURES = [Path(__file__).parent / "rasm" / f"{i}.png" for i in range(1, 5)]
EDIT_PROFILE = "tg://settings/edit"  # Chat Automation shu sahifa ichida, o'ziga havola hali yo'q


def keyboard(*rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [b if isinstance(b, Btn) else Btn(text=b[0], callback_data=b[1]) for b in row] for row in rows if row])


def extract(m: Message) -> dict:
    """Xabardan matn, havola va faylni oladi."""
    text = m.text or m.caption or ""
    urls = []
    for e in m.entities or m.caption_entities or []:
        if e.type in ("url", "text_link"):
            shown = e.extract_from(text)
            urls.append((e.url or shown, shown))
    if m.reply_markup:
        for row in m.reply_markup.inline_keyboard:
            urls += [(b.url, b.text) for b in row if b.url]
    return {"text": text, "urls": urls, "file_name": m.document.file_name if m.document else None,
            "mime": m.document.mime_type if m.document else None}


def show_links(r: Report) -> str:
    """Havolani bosib bo'lmaydigan qilib ko'rsatadi, mashhur saytlarniki bosiladi."""
    lines = []
    for url, risk, _ in r.links[:3]:
        host = split_url(url)[1]
        if r.fraud and risk != Risk.SAFE:
            lines.append(f"Havola: <code>{escape(host.replace('.', '[.]'))}</code>")
        elif risk == Risk.SAFE:
            lines.append(f"Havola: {escape(url[:300])}")
        else:
            safe = url[:300].replace("://", "[:]//").replace(".", "[.]")
            lines.append(f"Havola: <code>{escape(safe)}</code>")
    return "\n".join(lines)


class Himoya:
    def __init__(self, bot: Bot, store: Store, admin_id: int = 0):
        self.bot, self.store, self.admin = bot, store, admin_id
        self.conns: OrderedDict[str, BusinessConnection] = OrderedDict()
        self.pending: OrderedDict[str, str] = OrderedDict()  # tugma -> havola kaliti, faqat xotirada
        self.photos: list[str] = []  # bir marta yuklangan rasmlar, qayta yuklanmaydi
        self.router = Router()
        r = self.router
        private = F.chat.type == "private"
        r.business_connection()(self.on_connection)
        r.business_message()(self.on_business)
        r.edited_business_message()(self.on_business)
        r.message(CommandStart(), private)(self.cmd_start)
        r.message(Command("ulash"), private)(self.cmd_connect)
        r.message(Command("ishonch"), private)(self.cmd_proof)
        r.message(Command("maxfiylik"), private)(self.cmd_privacy)
        r.message(Command("yordam"), private)(self.cmd_help)
        r.message(Command("sozlama"), private)(self.cmd_settings)
        r.message(Command("ochirish"), private)(self.cmd_forget)
        r.message(Command("stat"), private)(self.cmd_stat)
        r.message(private)(self.on_check)
        r.callback_query()(self.on_button)

    # --- yordamchilar ---
    async def send(self, chat_id: int, text: str, kb=None) -> bool:
        for _ in range(3):
            try:
                await self.bot.send_message(chat_id, text, reply_markup=kb)
                return True
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except TelegramAPIError as e:
                log.warning("xabar yuborilmadi: %s", type(e).__name__)
                return False
        return False

    async def connection(self, conn_id: str) -> BusinessConnection:
        if conn_id not in self.conns:
            self.remember(await self.bot.get_business_connection(conn_id))
        return self.conns[conn_id]

    def remember(self, c: BusinessConnection) -> None:
        self.conns[c.id] = c
        self.conns.move_to_end(c.id)
        while len(self.conns) > 20000:
            self.conns.popitem(last=False)

    def report_button(self, r: Report):
        """'Xavfli' tugmasi: havola bo'lsa va hali ro'yxatda bo'lmasa."""
        for url, risk, _ in r.links:
            key = url_key(url)
            if Risk.SAFE < risk < Risk.BLOCKED and len(key) <= 500 and can_block(key):
                token = secrets.token_hex(8)
                self.pending[token] = key
                while len(self.pending) > 20000:
                    self.pending.popitem(last=False)
                return "🚫 Xavfli", f"r:{token}"
        return None

    # --- ulangan akkaunt ---
    async def on_connection(self, c: BusinessConnection) -> None:
        if not c.is_enabled:
            self.conns.pop(c.id, None)
            self.store.forget(c.user.id)
            await self.send(c.user_chat_id, T.DISCONNECTED)
            return
        self.remember(c)
        self.store.connect(c.user.id, c.id)
        can_delete = bool(c.rights and c.rights.can_delete_all_messages)
        hours = self.store.owner(c.user.id)["hours"]
        await self.send(c.user_chat_id, T.CONNECTED.format(hours=hours) + ("" if can_delete else T.NO_RIGHT))

    async def on_business(self, m: Message) -> None:
        if m.chat.type != "private" or not m.business_connection_id or not m.from_user:
            return
        conn = await self.connection(m.business_connection_id)
        me = conn.user.id
        owner = self.store.owner(me)
        if not conn.is_enabled or not owner:
            return  # /ochirish bosilgan yoki uzilgan
        now = self.store.now()
        learning = now - owner["since"] < LEARNING
        if m.from_user.id == me:
            # Avtomatik javob va tahrir "javob yozdi" deb hisoblanmaydi
            if not (m.sender_business_bot or m.is_from_offline or m.edit_date):
                self.store.replied(me, m.chat.id, learning)
            return
        if m.from_user.id == TELEGRAM_ID:
            return
        row = self.store.incoming(me, m.chat.id)
        chat = Chat(known=bool(row["known"]), active=now - row["last_reply"] < owner["hours"] * 3600,
                    learning=learning, skip_safe=bool(owner["skip_safe"]))
        r = analyze(**extract(m), blocked=self.store.is_blocked, scan=False)
        action = decide(r, chat)

        impostor = "" if chat.known else fake_name(m.from_user.full_name, m.from_user.username)
        name_new = bool(impostor) and not row["name_warned"]
        money_new = r.money and now - row["money_at"] > MONEY_PAUSE
        if action is Action.NONE and not name_new and not money_new:
            return
        if name_new:
            self.store.mark(row["id"], "name_warned", 1)
        if r.money:
            self.store.mark(row["id"], "money_at", now)

        failed = False
        if action is Action.DELETE:
            failed = not await self.delete(conn, m.message_id)
        deleted = action is Action.DELETE and not failed
        self.store.count("deleted" if deleted else "warned")
        await self.alert(conn, m, r, chat, row["id"], deleted, failed, impostor)

    async def delete(self, conn: BusinessConnection, message_id: int) -> bool:
        if not (conn.rights and conn.rights.can_delete_all_messages):
            return False
        try:
            return await self.bot.delete_business_messages(business_connection_id=conn.id, message_ids=[message_id])
        except TelegramAPIError as e:
            log.warning("o'chirilmadi: %s", type(e).__name__)
            return False

    async def alert(self, conn, m: Message, r: Report, chat: Chat, chat_key: str,
                    deleted: bool, failed: bool, impostor: str) -> None:
        name = escape(m.from_user.full_name[:64])
        what = "APK fayl" if r.file == "apk" else "xavfli turdagi fayl" if r.file else "havola" if r.links else "xabar"
        head = f"🗑 <b>O'chirildi:</b> {name} {what} yubordi" if deleted else f"⚠️ <b>DIQQAT:</b> {name} {what} yubordi"
        parts = [head]
        if m.document and r.file:
            parts.append(f"Fayl: <code>{escape((m.document.file_name or 'nomsiz')[:100])}</code>")
        if r.links:
            parts.append(show_links(r))
        if impostor == "kin":
            parts.append("❗️ Bu odam o'zini <b>yaqin qarindoshingiz</b> deb nomlagan, lekin tanishlaringiz ichida yo'q.")
        elif impostor == "org":
            parts.append("❗️ Bu odam o'zini <b>tashkilot yoki xizmat</b> deb nomlagan. Rasmiy ekaniga ishonmang.")
        parts += [f"• {escape(x)}" for x in r.reasons()]
        if failed:
            parts.append(T.ERROR_DELETE)
        if chat.known or r.money or impostor:
            parts.append("Akkaunt o'g'irlangan yoki soxta bo'lishi mumkin. Avval <b>telefon qilib so'rang</b>.")
        first = []
        if not deleted:
            first.append(("🗑 O'chirish", f"d:{m.message_id}"))
        # Aniq firibgarlikda "Ishonaman" taklif qilinmaydi
        if not chat.known and not r.fraud:
            first.append(("✅ Ishonaman", f"t:{chat_key}"))
        elif not deleted:
            first.append(("✅ O'zi yuborgan", "ok"))
        second = [b for b in [self.report_button(r)] if b]
        await self.send(conn.user_chat_id, "\n".join(parts), keyboard(first, second) if first or second else None)

    # --- botning o'z chati ---
    async def cmd_start(self, m: Message) -> None:
        on = self.store.owner(m.from_user.id) is not None
        await m.answer(T.START + (T.START_ON if on else ""), reply_markup=keyboard(
            [] if on else [(T.B_CONNECT, "c")], [(T.B_CHECK, "k")], [(T.B_PROOF, "p")], [(T.B_STOLEN, "h:0")]))

    async def send_pictures(self, chat_id: int) -> None:
        """4 ta rasmli yo'riqnoma. Yuborilmasa, matn va tugmalar baribir ketadi."""
        try:
            sent = await self.bot.send_media_group(chat_id, [
                InputMediaPhoto(media=x) for x in self.photos or [FSInputFile(p) for p in PICTURES]])
            self.photos = [m.photo[-1].file_id for m in sent if m.photo]
        except (TelegramAPIError, OSError) as e:
            self.photos = []
            log.warning("rasmlar yuborilmadi: %s", type(e).__name__)

    async def connect_guide(self, chat_id: int) -> None:
        await self.send_pictures(chat_id)
        me = await self.bot.me()
        await self.send(chat_id, T.CONNECT, keyboard(
            [Btn(text=T.B_COPY, copy_text=CopyTextButton(text=f"@{me.username}"))],
            [Btn(text=T.B_OPEN, url=EDIT_PROFILE)], [(T.B_STATUS, "u")]))

    async def proof(self, user_id: int) -> str:
        """Ruxsatlarni xotiradan emas, har safar Telegram'ning o'zidan so'raydi."""
        about, owner = self.store.about(user_id), self.store.owner(user_id)
        rights = T.RIGHTS_NONE
        if owner:
            try:
                conn = await self.bot.get_business_connection(owner["conn"])
                self.remember(conn)
                if conn.is_enabled and conn.user.id == user_id:
                    lines, extra = [T.RIGHTS_HEAD], False
                    for field, name, needed in T.RIGHTS:
                        on = bool(conn.rights and getattr(conn.rights, field, False))
                        extra |= on and not needed
                        lines.append(f"{'✅' if on and needed else '⚠️' if on else '🚫'} {name}: {'bor' if on else 'yoq'}".replace("yoq", "yo'q"))
                    rights = "\n".join(lines + ([T.RIGHTS_EXTRA] if extra else []))
            except TelegramAPIError as e:
                log.warning("ruxsat olinmadi: %s", type(e).__name__)
                rights = "<b>Ruxsatlar:</b> Telegram'dan olib bo'lmadi, birozdan keyin qaytaring."
        return T.PROOF.format(rights=rights, stored=T.STORED.format(**about) if about else T.STORED_NONE)

    async def cmd_proof(self, m: Message) -> None:
        await m.answer(await self.proof(m.from_user.id))

    async def cmd_connect(self, m: Message) -> None:
        await self.connect_guide(m.chat.id)

    async def cmd_privacy(self, m: Message) -> None:
        await m.answer(T.PRIVACY)

    async def cmd_help(self, m: Message) -> None:
        await m.answer(T.HELP_STEPS[0], reply_markup=keyboard([("Keyingi qadam ➡️", "h:1")]))

    def settings_kb(self, owner) -> InlineKeyboardMarkup:
        return keyboard([(("✅ " if h == owner["hours"] else "") + f"{h} soat", f"s:{h}") for h in HOURS],
                        [("Mashhur saytlar: " + ("tegmaydi ✅" if owner["skip_safe"] else "o'chiradi"), "s:safe")])

    async def cmd_settings(self, m: Message) -> None:
        owner = self.store.owner(m.from_user.id)
        await (m.answer(T.SETTINGS, reply_markup=self.settings_kb(owner)) if owner else
               m.answer(T.NOT_CONNECTED, reply_markup=keyboard([(T.B_CONNECT, "c")])))

    async def cmd_forget(self, m: Message) -> None:
        self.store.forget(m.from_user.id)
        await m.answer(T.FORGOT)

    async def cmd_stat(self, m: Message) -> None:
        if not self.admin or m.from_user.id != self.admin:
            return
        s = self.store.summary()
        await m.answer(f"Ulangan: {s['owners']}\nO'chirilgan: {s.get('deleted', 0)}\nOgohlantirilgan: {s.get('warned', 0)}\n"
                       f"Tekshirilgan: {s.get('checked', 0)}\nQora ro'yxat: {s['blocklist']}")

    async def on_check(self, m: Message) -> None:
        data = extract(m)
        if not (data["text"] or data["urls"] or m.document):
            await m.answer(T.UNSUPPORTED)
            return
        r = analyze(**data, blocked=self.store.is_blocked)
        level = "danger" if r.fraud or r.file == "apk" else \
            "suspect" if r.file or r.suspicious or r.worst > Risk.SAFE or r.money or r.hidden or r.strong_bait else "clear"
        self.store.count("checked")
        button = self.report_button(r)
        text = "\n".join([T.VERDICT[level], *(f"• {escape(x)}" for x in r.reasons())])
        await m.answer(text, reply_markup=keyboard([button]) if button else None)

    # --- tugmalar ---
    async def on_button(self, q: CallbackQuery) -> None:
        kind, _, arg = (q.data or "").partition(":")
        note = ""
        if kind == "ok":
            note = "Yaxshi"
            await self.strip(q)
        elif kind == "c":
            await self.connect_guide(q.from_user.id)
        elif kind == "p":
            await self.send(q.from_user.id, await self.proof(q.from_user.id))
        elif kind == "k":
            await self.send(q.from_user.id, T.HOW_CHECK)
        elif kind == "u":
            note = T.IS_ON if self.store.owner(q.from_user.id) else T.NOT_YET
        elif kind == "t":
            done = self.store.trust(q.from_user.id, arg)
            note = "Tanish deb belgilandi. Uzoq jim turib yuborsa, baribir tekshiraman." if done else "Yozuv topilmadi"
        elif kind == "d" and arg.isdigit():
            note = await self.button_delete(q, int(arg))
        elif kind == "r":
            note = await self.button_report(q, arg)
        elif kind == "h" and arg.isdigit() and int(arg) < len(T.HELP_STEPS):
            i = int(arg)
            more = keyboard([("Keyingi qadam ➡️", f"h:{i + 1}")]) if i + 1 < len(T.HELP_STEPS) else None
            if i:
                await self.strip(q)
            await self.send(q.from_user.id, T.HELP_STEPS[i], more)
        elif kind == "s":
            note = await self.button_setting(q, arg)
        elif kind in ("b", "n") and arg.isdigit() and self.admin and q.from_user.id == self.admin:
            key = self.store.resolve(int(arg), kind == "b")
            note = ("Bloklandi" if kind == "b" else "Rad etildi") if key else "Topilmadi"
            if key:
                await self.show_result(q, (T.ADMIN_BLOCKED if kind == "b" else T.ADMIN_REJECTED).format(key=self.defang(key)))
        try:
            await q.answer(note)
        except TelegramAPIError:
            pass  # tugma eskirgan

    @staticmethod
    def defang(key: str) -> str:
        return escape(key[:500].replace(".", "[.]"))

    async def show_result(self, q: CallbackQuery, text: str) -> None:
        """Savol o'rniga natijani yozadi, tugmalar yo'qoladi."""
        try:
            await self.bot.edit_message_text(text, chat_id=q.message.chat.id, message_id=q.message.message_id)
        except (TelegramAPIError, AttributeError):
            pass

    async def strip(self, q: CallbackQuery) -> None:
        try:
            await self.bot.edit_message_reply_markup(chat_id=q.message.chat.id, message_id=q.message.message_id)
        except (TelegramAPIError, AttributeError):
            pass

    async def button_delete(self, q: CallbackQuery, message_id: int) -> str:
        owner = self.store.owner(q.from_user.id)
        if not owner:
            return "Bot akkauntingizga ulanmagan"
        try:
            conn = await self.connection(owner["conn"])
        except TelegramAPIError:
            return "Ulanish topilmadi"
        if conn.user.id == q.from_user.id and await self.delete(conn, message_id):
            await self.strip(q)
            return "O'chirildi"
        return "O'chira olmadim. Ruxsatni tekshiring yoki o'zingiz o'chiring."

    async def button_report(self, q: CallbackQuery, token: str) -> str:
        key = self.pending.get(token)
        if not key:
            return "Tugma eskirgan. Xabarni botga forward qiling."
        res = self.store.report(q.from_user.id, key)
        if not res:
            return "Bugungi chegara tugadi, ertaga davom eting."
        rid, votes, fresh = res
        if fresh and votes in (1, 5, 20) and self.admin:
            await self.send(self.admin, T.ADMIN_ASK.format(
                votes=votes, key=self.defang(key), scope=T.SCOPE_LINK if "/" in key else T.SCOPE_SITE),
                keyboard([("🚫 Bloklash", f"b:{rid}"), ("↩️ Rad etish", f"n:{rid}")]))
        return "Rahmat! Havola tekshiruvga yuborildi."

    async def button_setting(self, q: CallbackQuery, arg: str) -> str:
        if not self.store.owner(q.from_user.id):
            return "Bot akkauntingizga ulanmagan"
        if arg == "safe":
            self.store.toggle_safe(q.from_user.id)
        elif arg.isdigit() and int(arg) in HOURS:
            self.store.set_hours(q.from_user.id, int(arg))
        else:
            return ""
        try:
            await self.bot.edit_message_reply_markup(chat_id=q.message.chat.id, message_id=q.message.message_id,
                                                     reply_markup=self.settings_kb(self.store.owner(q.from_user.id)))
        except (TelegramAPIError, AttributeError):
            pass
        return "Saqlandi"


async def set_profile(bot: Bot) -> None:
    """Bot menyusi va tavsifi. Xato bo'lsa ham bot ishlayveradi."""
    try:
        await bot.set_my_commands([BotCommand(command=c, description=d) for c, d in T.COMMANDS])
        await bot.set_my_short_description(T.ABOUT)
        await bot.set_my_description(T.DESCRIPTION)
    except TelegramAPIError as e:
        log.warning("bot tavsifi yangilanmadi: %s", type(e).__name__)


def make_bot(token: str, **kw) -> Bot:
    return Bot(token, default=DefaultBotProperties(
        parse_mode="HTML", link_preview=LinkPreviewOptions(is_disabled=True)), **kw)


def build(bot: Bot, store: Store, admin_id: int = 0) -> tuple[Dispatcher, Himoya]:
    dp, app = Dispatcher(), Himoya(bot, store, admin_id)
    dp.include_router(app.router)
    return dp, app


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    bot = make_bot(os.environ["BOT_TOKEN"])
    store = Store(os.environ.get("DB_PATH", "himoya.db"), os.environ["HIMOYA_SECRET"])
    dp, _ = build(bot, store, int(os.environ.get("ADMIN_ID") or 0))
    me = await bot.me()
    if not me.can_connect_to_business:
        log.warning("BotFather'da Business Mode yoqilmagan: botni akkauntga ulab bo'lmaydi")
    await set_profile(bot)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
