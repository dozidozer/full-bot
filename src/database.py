import time
import logging
from typing import Optional
import aiosqlite
from config import DB_PATH

log = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.path = str(DB_PATH)
        self.db: Optional[aiosqlite.Connection] = None

    async def init(self) -> None:
        self.db = await aiosqlite.connect(self.path)
        await self.db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id    INTEGER PRIMARY KEY,
                username   TEXT,
                lang       TEXT DEFAULT 'fa',
                joined_at  INTEGER,
                last_seen  INTEGER,
                downloads  INTEGER DEFAULT 0,
                banned     INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS stats (
                key   TEXT PRIMARY KEY,
                value INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_users_banned ON users(banned);
        """)
        await self.db.commit()
        log.info("Database ready")

    async def close(self) -> None:
        if self.db: await self.db.close()

    async def ensure_user(self, user_id: int, username: str = "") -> None:
        now = int(time.time())
        await self.db.execute("""
            INSERT INTO users (user_id, username, joined_at, last_seen)
            VALUES (?,?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET
              username=excluded.username, last_seen=excluded.last_seen
        """, (user_id, username, now, now))
        await self.db.commit()

    async def get_lang(self, user_id: int) -> str:
        async with self.db.execute("SELECT lang FROM users WHERE user_id=?", (user_id,)) as c:
            row = await c.fetchone()
            return row[0] if row else "fa"

    async def set_lang(self, user_id: int, lang: str) -> None:
        await self.db.execute("UPDATE users SET lang=? WHERE user_id=?", (lang, user_id))
        await self.db.commit()

    async def is_banned(self, user_id: int) -> bool:
        async with self.db.execute("SELECT banned FROM users WHERE user_id=?", (user_id,)) as c:
            row = await c.fetchone()
            return bool(row and row[0])

    async def ban(self, user_id: int, banned: bool = True) -> None:
        await self.db.execute("UPDATE users SET banned=? WHERE user_id=?", (1 if banned else 0, user_id))
        await self.db.commit()

    async def incr_downloads(self, user_id: int) -> None:
        await self.db.execute("UPDATE users SET downloads=downloads+1 WHERE user_id=?", (user_id,))
        await self.db.commit()

    async def bump(self, key: str) -> None:
        await self.db.execute("""
            INSERT INTO stats(key,value) VALUES(?,1)
            ON CONFLICT(key) DO UPDATE SET value=value+1
        """, (key,))
        await self.db.commit()

    async def stat(self, key: str) -> int:
        async with self.db.execute("SELECT value FROM stats WHERE key=?", (key,)) as c:
            r = await c.fetchone()
            return r[0] if r else 0

    async def total_users(self) -> int:
        async with self.db.execute("SELECT COUNT(*) FROM users") as c:
            r = await c.fetchone()
            return r[0] if r else 0

    async def all_user_ids(self):
        async with self.db.execute("SELECT user_id FROM users WHERE banned=0") as c:
            return [row[0] async for row in c]
