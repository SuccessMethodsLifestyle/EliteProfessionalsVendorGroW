"""Broadcast a message to all registered groups."""
from __future__ import annotations

import asyncio
import structlog
from telegram import Bot, Message
from telegram.error import TelegramError

from database.connection import get_db

logger = structlog.get_logger()


async def get_all_chat_ids() -> list[int]:
    async with get_db() as db:
        rows = await (
            await db.execute("SELECT chat_id FROM groups")
        ).fetchall()
        return [r[0] for r in rows]


async def broadcast(bot: Bot, message: Message) -> tuple[int, int]:
    """
    Forward/copy `message` to all registered groups.
    Returns (success_count, fail_count).
    """
    chat_ids = await get_all_chat_ids()
    success = 0
    fail = 0
    for chat_id in chat_ids:
        try:
            await message.copy(chat_id)
            success += 1
        except TelegramError as e:
            logger.warning("Broadcast failed", chat_id=chat_id, error=str(e))
            fail += 1
        await asyncio.sleep(0.05)  # avoid flooding Telegram
    return success, fail
