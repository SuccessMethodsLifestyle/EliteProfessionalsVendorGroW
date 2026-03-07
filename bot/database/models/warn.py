"""Warn records repository."""
from __future__ import annotations

from database.connection import get_db


async def add_warn(chat_id: int, user_id: int, warned_by: int, reason: str = "") -> int:
    """Add a warning and return the new total warn count."""
    async with get_db() as db:
        await db.execute(
            "INSERT INTO warns (chat_id, user_id, warned_by, reason) VALUES (?,?,?,?)",
            (chat_id, user_id, warned_by, reason),
        )
        await db.commit()
        row = await (
            await db.execute(
                "SELECT COUNT(*) FROM warns WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            )
        ).fetchone()
        return row[0]


async def get_warns(chat_id: int, user_id: int) -> list[dict]:
    async with get_db() as db:
        rows = await (
            await db.execute(
                "SELECT * FROM warns WHERE chat_id=? AND user_id=? ORDER BY created_at",
                (chat_id, user_id),
            )
        ).fetchall()
        return [dict(r) for r in rows]


async def count_warns(chat_id: int, user_id: int) -> int:
    async with get_db() as db:
        row = await (
            await db.execute(
                "SELECT COUNT(*) FROM warns WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            )
        ).fetchone()
        return row[0]


async def remove_warn(warn_id: int) -> None:
    async with get_db() as db:
        await db.execute("DELETE FROM warns WHERE id=?", (warn_id,))
        await db.commit()


async def clear_warns(chat_id: int, user_id: int) -> int:
    """Delete all warns for a user. Returns count deleted."""
    async with get_db() as db:
        cur = await db.execute(
            "DELETE FROM warns WHERE chat_id=? AND user_id=?", (chat_id, user_id)
        )
        await db.commit()
        return cur.rowcount
