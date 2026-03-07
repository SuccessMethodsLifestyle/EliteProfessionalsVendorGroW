"""Federation repository — federations, member chats, and bans."""
from __future__ import annotations

import uuid

from database.connection import get_db


async def create_federation(name: str, owner_id: int) -> str:
    fed_id = str(uuid.uuid4())
    async with get_db() as db:
        await db.execute(
            "INSERT INTO federations (fed_id, name, owner_id) VALUES (?,?,?)",
            (fed_id, name, owner_id),
        )
        await db.commit()
    return fed_id


async def get_federation(fed_id: str) -> dict | None:
    async with get_db() as db:
        row = await (
            await db.execute("SELECT * FROM federations WHERE fed_id=?", (fed_id,))
        ).fetchone()
        return dict(row) if row else None


async def join_federation(fed_id: str, chat_id: int) -> None:
    async with get_db() as db:
        await db.execute(
            "INSERT OR IGNORE INTO fed_chats (fed_id, chat_id) VALUES (?,?)",
            (fed_id, chat_id),
        )
        await db.commit()


async def leave_federation(fed_id: str, chat_id: int) -> None:
    async with get_db() as db:
        await db.execute(
            "DELETE FROM fed_chats WHERE fed_id=? AND chat_id=?", (fed_id, chat_id)
        )
        await db.commit()


async def get_fed_chats(fed_id: str) -> list[int]:
    async with get_db() as db:
        rows = await (
            await db.execute(
                "SELECT chat_id FROM fed_chats WHERE fed_id=?", (fed_id,)
            )
        ).fetchall()
        return [r[0] for r in rows]


async def add_fed_ban(fed_id: str, user_id: int, banned_by: int, reason: str = "") -> None:
    async with get_db() as db:
        await db.execute(
            """
            INSERT INTO fed_bans (fed_id, user_id, banned_by, reason)
            VALUES (?,?,?,?)
            ON CONFLICT(fed_id, user_id) DO UPDATE SET
                reason=excluded.reason, banned_by=excluded.banned_by,
                created_at=CURRENT_TIMESTAMP
            """,
            (fed_id, user_id, banned_by, reason),
        )
        await db.commit()


async def remove_fed_ban(fed_id: str, user_id: int) -> bool:
    async with get_db() as db:
        cur = await db.execute(
            "DELETE FROM fed_bans WHERE fed_id=? AND user_id=?", (fed_id, user_id)
        )
        await db.commit()
        return cur.rowcount > 0


async def is_fed_banned(fed_id: str, user_id: int) -> dict | None:
    async with get_db() as db:
        row = await (
            await db.execute(
                "SELECT * FROM fed_bans WHERE fed_id=? AND user_id=?", (fed_id, user_id)
            )
        ).fetchone()
        return dict(row) if row else None


async def list_fed_bans(fed_id: str) -> list[dict]:
    async with get_db() as db:
        rows = await (
            await db.execute(
                "SELECT * FROM fed_bans WHERE fed_id=? ORDER BY created_at DESC", (fed_id,)
            )
        ).fetchall()
        return [dict(r) for r in rows]


async def get_chat_federation(chat_id: int) -> str | None:
    async with get_db() as db:
        row = await (
            await db.execute(
                "SELECT fed_id FROM fed_chats WHERE chat_id=?", (chat_id,)
            )
        ).fetchone()
        return row[0] if row else None
