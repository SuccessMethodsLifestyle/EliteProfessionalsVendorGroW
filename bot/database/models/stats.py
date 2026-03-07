"""Statistics repository — per-chat daily counters."""
from __future__ import annotations

from datetime import date

from database.connection import get_db


async def increment(chat_id: int, field: str, amount: int = 1) -> None:
    allowed = {"messages", "joins", "leaves", "bans"}
    if field not in allowed:
        raise ValueError(f"Unknown stats field: {field}")
    today = date.today().isoformat()
    async with get_db() as db:
        await db.execute(
            f"""
            INSERT INTO stats (chat_id, date, {field})
            VALUES (?, ?, ?)
            ON CONFLICT(chat_id, date) DO UPDATE SET
                {field} = {field} + excluded.{field}
            """,
            (chat_id, today, amount),
        )
        await db.commit()


async def get_stats(chat_id: int, days: int = 7) -> list[dict]:
    async with get_db() as db:
        rows = await (
            await db.execute(
                """
                SELECT * FROM stats
                WHERE chat_id=?
                  AND date >= date('now', ? || ' days')
                ORDER BY date
                """,
                (chat_id, f"-{days}"),
            )
        ).fetchall()
        return [dict(r) for r in rows]
