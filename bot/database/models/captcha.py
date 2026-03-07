"""Captcha challenge record repository."""
from __future__ import annotations

from datetime import datetime

from database.connection import get_db


async def create_challenge(
    chat_id: int,
    user_id: int,
    answer: str,
    expires_at: datetime,
    message_id: int | None = None,
) -> None:
    async with get_db() as db:
        await db.execute(
            """
            INSERT INTO captcha_challenges (chat_id, user_id, answer, expires_at, message_id)
            VALUES (?,?,?,?,?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET
                answer=excluded.answer, expires_at=excluded.expires_at,
                message_id=excluded.message_id
            """,
            (chat_id, user_id, answer, expires_at.isoformat(), message_id),
        )
        await db.commit()


async def get_challenge(chat_id: int, user_id: int) -> dict | None:
    async with get_db() as db:
        row = await (
            await db.execute(
                "SELECT * FROM captcha_challenges WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            )
        ).fetchone()
        return dict(row) if row else None


async def delete_challenge(chat_id: int, user_id: int) -> None:
    async with get_db() as db:
        await db.execute(
            "DELETE FROM captcha_challenges WHERE chat_id=? AND user_id=?",
            (chat_id, user_id),
        )
        await db.commit()
