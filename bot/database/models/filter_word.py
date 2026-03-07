"""Blacklist/filter word repository."""
from __future__ import annotations

from database.connection import get_db


async def add_word(chat_id: int, word: str) -> bool:
    """Returns True if inserted, False if already exists."""
    try:
        async with get_db() as db:
            await db.execute(
                "INSERT INTO filter_words (chat_id, word) VALUES (?,?)",
                (chat_id, word.lower()),
            )
            await db.commit()
        return True
    except Exception:
        return False


async def remove_word(chat_id: int, word: str) -> bool:
    async with get_db() as db:
        cur = await db.execute(
            "DELETE FROM filter_words WHERE chat_id=? AND word=?",
            (chat_id, word.lower()),
        )
        await db.commit()
        return cur.rowcount > 0


async def list_words(chat_id: int) -> list[str]:
    async with get_db() as db:
        rows = await (
            await db.execute(
                "SELECT word FROM filter_words WHERE chat_id=? ORDER BY word", (chat_id,)
            )
        ).fetchall()
        return [r[0] for r in rows]


async def is_blacklisted(chat_id: int, text: str) -> str | None:
    """Return the first matched blacklisted word, or None."""
    words = await list_words(chat_id)
    text_lower = text.lower()
    for w in words:
        if w in text_lower:
            return w
    return None
