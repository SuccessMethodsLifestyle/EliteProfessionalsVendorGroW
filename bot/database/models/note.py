"""Notes/FAQ repository."""
from __future__ import annotations

from database.connection import get_db


async def save_note(chat_id: int, key: str, content: str, created_by: int) -> None:
    async with get_db() as db:
        await db.execute(
            """
            INSERT INTO notes (chat_id, key, content, created_by)
            VALUES (?,?,?,?)
            ON CONFLICT(chat_id, key) DO UPDATE SET content=excluded.content
            """,
            (chat_id, key.lower(), content, created_by),
        )
        await db.commit()


async def get_note(chat_id: int, key: str) -> dict | None:
    async with get_db() as db:
        row = await (
            await db.execute(
                "SELECT * FROM notes WHERE chat_id=? AND key=?", (chat_id, key.lower())
            )
        ).fetchone()
        return dict(row) if row else None


async def list_notes(chat_id: int) -> list[str]:
    async with get_db() as db:
        rows = await (
            await db.execute(
                "SELECT key FROM notes WHERE chat_id=? ORDER BY key", (chat_id,)
            )
        ).fetchall()
        return [r[0] for r in rows]


async def delete_note(chat_id: int, key: str) -> bool:
    async with get_db() as db:
        cur = await db.execute(
            "DELETE FROM notes WHERE chat_id=? AND key=?", (chat_id, key.lower())
        )
        await db.commit()
        return cur.rowcount > 0
