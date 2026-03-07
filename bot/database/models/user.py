"""User repository — upsert and lookup user records."""
from __future__ import annotations

from telegram import User

from database.connection import get_db


async def upsert_user(user: User) -> None:
    async with get_db() as db:
        await db.execute(
            """
            INSERT INTO users (user_id, username, first_name, last_name, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
                username   = excluded.username,
                first_name = excluded.first_name,
                last_name  = excluded.last_name,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user.id, user.username, user.first_name, user.last_name),
        )
        await db.commit()


async def get_user(user_id: int) -> dict | None:
    async with get_db() as db:
        row = await (
            await db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        ).fetchone()
        return dict(row) if row else None
