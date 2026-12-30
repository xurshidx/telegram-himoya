"""SQLite baza. Ism, matn, telefon yoki ochiq Telegram raqami saqlanmaydi."""
import hashlib
import hmac
import os
import sqlite3
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS owners(
  id TEXT PRIMARY KEY, conn TEXT NOT NULL, since INTEGER NOT NULL,
  hours INTEGER NOT NULL DEFAULT 3, skip_safe INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS chats(
  id TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES owners(id) ON DELETE CASCADE,
  known INTEGER NOT NULL DEFAULT 0, trusted INTEGER NOT NULL DEFAULT 0,
  last_reply INTEGER NOT NULL DEFAULT 0, money_at INTEGER NOT NULL DEFAULT 0,
  name_warned INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS chats_owner ON chats(owner);
CREATE TABLE IF NOT EXISTS blocklist(key TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS reports(
  id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT UNIQUE NOT NULL,
  status TEXT NOT NULL DEFAULT 'new', at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS votes(
  report INTEGER NOT NULL, voter TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY(report, voter));
CREATE TABLE IF NOT EXISTS stats(name TEXT PRIMARY KEY, n INTEGER NOT NULL);
"""
SEED = ("bstnd.in/VboqF", "bstnd.in/sziRc")
DAY = 86400


class Store:
    def __init__(self, path: str, secret: str, now=time.time):
        if len(secret) < 32:
            raise ValueError("HIMOYA_SECRET kamida 32 belgi bo'lishi kerak")
        self._secret, self._now = secret.encode(), now
        if path != ":memory:":
            os.close(os.open(path, os.O_CREAT, 0o600))
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA secure_delete=ON")
        self.db.executescript(SCHEMA)
        self.db.executemany("INSERT OR IGNORE INTO blocklist VALUES(?)", [(k,) for k in SEED])

    def now(self) -> int:
        return int(self._now())

    def _hash(self, value: str) -> str:
        return hmac.new(self._secret, value.encode(), hashlib.sha256).hexdigest()[:32]

    def owner_key(self, user_id: int) -> str:
        return self._hash(f"o:{user_id}")

    def chat_key(self, owner_id: int, chat_id: int) -> str:
        return self._hash(f"c:{owner_id}:{chat_id}")

    def connect(self, owner_id: int, conn: str) -> None:
        self.db.execute("INSERT INTO owners(id,conn,since) VALUES(?,?,?) "
                        "ON CONFLICT(id) DO UPDATE SET conn=excluded.conn",
                        (self.owner_key(owner_id), conn, self.now()))

    def forget(self, owner_id: int) -> None:
        self.db.execute("DELETE FROM owners WHERE id=?", (self.owner_key(owner_id),))

    def owner(self, owner_id: int):
        return self.db.execute("SELECT * FROM owners WHERE id=?", (self.owner_key(owner_id),)).fetchone()

    def about(self, owner_id: int) -> dict | None:
        """Shu odam haqida bazada nima borligi."""
        owner = self.owner(owner_id)
        if not owner:
            return None
        n, known = self.db.execute("SELECT COUNT(*), COALESCE(SUM(known),0) FROM chats WHERE owner=?", (owner["id"],)).fetchone()
        return {"chats": n, "known": known, "since": time.strftime("%d.%m.%Y", time.gmtime(owner["since"] + 5 * 3600))}

    def set_hours(self, owner_id: int, hours: int) -> None:
        self.db.execute("UPDATE owners SET hours=? WHERE id=?", (hours, self.owner_key(owner_id)))

    def toggle_safe(self, owner_id: int) -> None:
        self.db.execute("UPDATE owners SET skip_safe=1-skip_safe WHERE id=?", (self.owner_key(owner_id),))

    def incoming(self, owner_id: int, chat_id: int):
        """Kelgan xabar: chat yozuvini (yo'q bo'lsa notanish deb ochib) qaytaradi."""
        key = self.chat_key(owner_id, chat_id)
        self.db.execute("INSERT OR IGNORE INTO chats(id,owner) VALUES(?,?)", (key, self.owner_key(owner_id)))
        return self.db.execute("SELECT * FROM chats WHERE id=?", (key,)).fetchone()

    def replied(self, owner_id: int, chat_id: int, learning: bool) -> None:
        """Egasi yozdi. Birinchi o'zi yozgan yoki o'rganish davri bo'lsa, tanish hisoblanadi."""
        self.db.execute(
            "INSERT INTO chats(id,owner,known,last_reply) VALUES(?,?,1,?) "
            "ON CONFLICT(id) DO UPDATE SET last_reply=excluded.last_reply, known=MAX(known,?)",
            (self.chat_key(owner_id, chat_id), self.owner_key(owner_id), self.now(), int(learning)))

    def trust(self, owner_id: int, chat_key: str) -> bool:
        return self.db.execute("UPDATE chats SET known=1, trusted=1 WHERE id=? AND owner=?",
                               (chat_key, self.owner_key(owner_id))).rowcount > 0

    _MARK = {"money_at": "UPDATE chats SET money_at=? WHERE id=?", "name_warned": "UPDATE chats SET name_warned=? WHERE id=?"}

    def mark(self, chat_key: str, column: str, value: int) -> None:
        self.db.execute(self._MARK[column], (value, chat_key))

    def is_blocked(self, key: str) -> bool:
        return self.db.execute("SELECT 1 FROM blocklist WHERE key=?", (key,)).fetchone() is not None

    def report(self, user_id: int, key: str):
        """(xabar id, ovozlar soni, yangi ovozmi) yoki None: kunlik chegara tugagan."""
        voter, now = self.owner_key(user_id), self.now()
        today = self.db.execute("SELECT COUNT(*) FROM votes WHERE voter=? AND at>?", (voter, now - DAY)).fetchone()[0]
        if today >= 10:
            return None
        self.db.execute("INSERT OR IGNORE INTO reports(key,at) VALUES(?,?)", (key, now))
        rid = self.db.execute("SELECT id FROM reports WHERE key=?", (key,)).fetchone()[0]
        fresh = self.db.execute("INSERT OR IGNORE INTO votes VALUES(?,?,?)", (rid, voter, now)).rowcount > 0
        count = self.db.execute("SELECT COUNT(*) FROM votes WHERE report=?", (rid,)).fetchone()[0]
        return rid, count, fresh

    def resolve(self, rid: int, block: bool) -> str | None:
        row = self.db.execute("SELECT key FROM reports WHERE id=?", (rid,)).fetchone()
        if not row:
            return None
        self.db.execute("UPDATE reports SET status=? WHERE id=?", ("blocked" if block else "rejected", rid))
        if block:
            self.db.execute("INSERT OR IGNORE INTO blocklist VALUES(?)", (row["key"],))
        return row["key"]

    def count(self, name: str) -> None:
        self.db.execute("INSERT INTO stats VALUES(?,1) ON CONFLICT(name) DO UPDATE SET n=n+1", (name,))

    def summary(self) -> dict:
        out = {r["name"]: r["n"] for r in self.db.execute("SELECT * FROM stats")}
        out["owners"] = self.db.execute("SELECT COUNT(*) FROM owners").fetchone()[0]
        out["blocklist"] = self.db.execute("SELECT COUNT(*) FROM blocklist").fetchone()[0]
        return out
