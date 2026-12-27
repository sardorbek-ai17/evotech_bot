"""SQLite bilan ishlash. Barcha so'rovlar shu faylda."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import aiosqlite

from .seed import COURSES, FAQ, PAGES

TZ = timezone(timedelta(hours=5))  # Toshkent

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, username TEXT, full_name TEXT,
    lang TEXT, blocked INTEGER DEFAULT 0, created_at TEXT);
CREATE TABLE IF NOT EXISTS courses(
    id INTEGER PRIMARY KEY AUTOINCREMENT, track TEXT DEFAULT 'other',
    title_uz TEXT, title_ru TEXT, desc_uz TEXT, desc_ru TEXT,
    duration_uz TEXT, duration_ru TEXT, lessons_uz TEXT, lessons_ru TEXT,
    audience_uz TEXT, audience_ru TEXT, prereq_uz TEXT, prereq_ru TEXT,
    syllabus_file_id TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS leads(
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT,
    name TEXT, phone TEXT, kind TEXT, course_id INTEGER, course_title TEXT,
    time_slot TEXT, status TEXT DEFAULT 'new', manager TEXT,
    created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS interests(
    user_id INTEGER, course_id INTEGER, PRIMARY KEY(user_id, course_id));
CREATE TABLE IF NOT EXISTS faq(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    q_uz TEXT, a_uz TEXT, q_ru TEXT, a_ru TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS questions(
    group_msg_id INTEGER PRIMARY KEY, user_id INTEGER);
"""

COURSE_FIELDS = ("title", "desc", "duration", "lessons", "audience", "prereq")


def now() -> str:
    return datetime.now(TZ).strftime("%Y-%m-%d %H:%M")


class Database:
    def __init__(self) -> None:
        self.conn: aiosqlite.Connection | None = None

    async def connect(self, path: Path) -> None:
        self.conn = await aiosqlite.connect(path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.executescript(SCHEMA)
        await self._seed()
        await self.conn.commit()

    async def close(self) -> None:
        if self.conn:
            await self.conn.close()

    async def _seed(self) -> None:
        """Birinchi ishga tushirishda namuna ma'lumotlarni yozadi."""
        if await self.get_setting("seeded"):
            return
        for course in COURSES:
            cols = ", ".join(course)
            marks = ", ".join("?" * len(course))
            await self.conn.execute(
                f"INSERT INTO courses({cols}) VALUES({marks})", tuple(course.values()))
        for item in FAQ:
            await self.conn.execute(
                "INSERT INTO faq(q_uz, a_uz, q_ru, a_ru) VALUES(?,?,?,?)", item)
        for key, value in PAGES.items():
            await self.set_setting(key, value)
        await self.set_setting("seeded", "1")

    async def _all(self, sql: str, *args) -> list[aiosqlite.Row]:
        async with self.conn.execute(sql, args) as cur:
            return list(await cur.fetchall())

    async def _one(self, sql: str, *args) -> aiosqlite.Row | None:
        async with self.conn.execute(sql, args) as cur:
            return await cur.fetchone()

    async def _exec(self, sql: str, *args) -> int:
        async with self.conn.execute(sql, args) as cur:
            last_id = cur.lastrowid
        await self.conn.commit()
        return last_id

    # ---------- foydalanuvchilar ----------
    async def upsert_user(self, user_id: int, username: str | None, full_name: str) -> None:
        await self._exec(
            "INSERT INTO users(id, username, full_name, created_at) VALUES(?,?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET username=excluded.username, "
            "full_name=excluded.full_name, blocked=0",
            user_id, username, full_name, now())

    async def get_lang(self, user_id: int) -> str | None:
        row = await self._one("SELECT lang FROM users WHERE id=?", user_id)
        return row["lang"] if row else None

    async def set_lang(self, user_id: int, lang: str) -> None:
        await self._exec("UPDATE users SET lang=? WHERE id=?", lang, user_id)

    async def set_blocked(self, user_id: int) -> None:
        await self._exec("UPDATE users SET blocked=1 WHERE id=?", user_id)

    async def audience(self, course_id: int | None) -> list[int]:
        """Broadcast qabul qiluvchilari: hamma yoki kursga qiziqqanlar."""
        if course_id is None:
            rows = await self._all("SELECT id FROM users WHERE blocked=0")
        else:
            rows = await self._all(
                "SELECT u.id FROM users u JOIN interests i ON i.user_id=u.id "
                "WHERE i.course_id=? AND u.blocked=0", course_id)
        return [r["id"] for r in rows]

    # ---------- kurslar ----------
    async def courses(self, only_active: bool = True):
        where = "WHERE active=1" if only_active else ""
        return await self._all(f"SELECT * FROM courses {where} ORDER BY id")

    async def course(self, course_id: int):
        return await self._one("SELECT * FROM courses WHERE id=?", course_id)

    async def add_course(self, title_uz: str, title_ru: str, track: str) -> int:
        values = {"track": track, "title_uz": title_uz, "title_ru": title_ru}
        for field in COURSE_FIELDS[1:]:
            values[f"{field}_uz"] = values[f"{field}_ru"] = "—"
        cols = ", ".join(values)
        marks = ", ".join("?" * len(values))
        # yangi kurs yashirin holda yaratiladi, admin to'ldirgach yoqadi
        return await self._exec(
            f"INSERT INTO courses({cols}, active) VALUES({marks}, 0)", *values.values())

    async def update_course(self, course_id: int, column: str, value) -> None:
        allowed = {f"{f}_{l}" for f in COURSE_FIELDS for l in ("uz", "ru")}
        allowed |= {"syllabus_file_id", "active"}
        if column not in allowed:
            raise ValueError(f"Noma'lum ustun: {column}")
        await self._exec(f"UPDATE courses SET {column}=? WHERE id=?", value, course_id)

    async def add_interest(self, user_id: int, course_id: int) -> None:
        await self._exec("INSERT OR IGNORE INTO interests VALUES(?,?)", user_id, course_id)

    # ---------- arizalar ----------
    async def add_lead(self, **data) -> int:
        data["created_at"] = data["updated_at"] = now()
        cols = ", ".join(data)
        marks = ", ".join("?" * len(data))
        return await self._exec(f"INSERT INTO leads({cols}) VALUES({marks})", *data.values())

    async def lead(self, lead_id: int):
        return await self._one("SELECT * FROM leads WHERE id=?", lead_id)

    async def has_open_lead(self, user_id: int, kind: str, course_id: int | None) -> bool:
        row = await self._one(
            "SELECT 1 FROM leads WHERE user_id=? AND kind=? AND course_id IS ? AND status='new'",
            user_id, kind, course_id)
        return row is not None

    async def set_status(self, lead_id: int, status: str, manager: str) -> None:
        await self._exec(
            "UPDATE leads SET status=?, manager=?, updated_at=? WHERE id=?",
            status, manager, now(), lead_id)

    async def leads(self, status: str | None = None, limit: int = 1_000_000, offset: int = 0):
        where, args = ("WHERE status=?", [status]) if status else ("", [])
        return await self._all(
            f"SELECT * FROM leads {where} ORDER BY id DESC LIMIT ? OFFSET ?",
            *args, limit, offset)

    async def stats(self) -> dict:
        week_ago = (datetime.now(TZ) - timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
        scalar = lambda row: row[0]
        return {
            "users": scalar(await self._one("SELECT COUNT(*) FROM users")),
            "blocked": scalar(await self._one("SELECT COUNT(*) FROM users WHERE blocked=1")),
            "leads": scalar(await self._one("SELECT COUNT(*) FROM leads")),
            "week": scalar(await self._one(
                "SELECT COUNT(*) FROM leads WHERE created_at>=?", week_ago)),
            "trial": scalar(await self._one("SELECT COUNT(*) FROM leads WHERE kind='trial'")),
            "by_status": await self._all("SELECT status, COUNT(*) n FROM leads GROUP BY status"),
            "by_course": await self._all(
                "SELECT course_title, COUNT(*) n FROM leads WHERE kind='course' "
                "GROUP BY course_id ORDER BY n DESC"),
        }

    # ---------- FAQ ----------
    async def faq(self):
        return await self._all("SELECT * FROM faq ORDER BY id")

    async def faq_item(self, faq_id: int):
        return await self._one("SELECT * FROM faq WHERE id=?", faq_id)

    async def add_faq(self, q_uz: str, a_uz: str, q_ru: str, a_ru: str) -> None:
        await self._exec(
            "INSERT INTO faq(q_uz, a_uz, q_ru, a_ru) VALUES(?,?,?,?)", q_uz, a_uz, q_ru, a_ru)

    async def delete_faq(self, faq_id: int) -> None:
        await self._exec("DELETE FROM faq WHERE id=?", faq_id)

    # ---------- sozlamalar ----------
    async def get_setting(self, key: str, default: str = "") -> str:
        row = await self._one("SELECT value FROM settings WHERE key=?", key)
        return row["value"] if row else default

    async def set_setting(self, key: str, value: str) -> None:
        await self._exec(
            "INSERT INTO settings VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value", key, value)

    # ---------- operatorga savollar ----------
    async def save_question(self, group_msg_id: int, user_id: int) -> None:
        await self._exec("INSERT OR REPLACE INTO questions VALUES(?,?)", group_msg_id, user_id)

    async def question_author(self, group_msg_id: int) -> int | None:
        row = await self._one("SELECT user_id FROM questions WHERE group_msg_id=?", group_msg_id)
        return row["user_id"] if row else None


db = Database()
