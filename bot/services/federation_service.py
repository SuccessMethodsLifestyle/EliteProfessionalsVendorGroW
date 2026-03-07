"""Federation ban propagation across multiple chats."""
from __future__ import annotations

import structlog
from telegram import Bot
from telegram.error import TelegramError

from database.models.fed_ban import (
    add_fed_ban, get_fed_chats, is_fed_banned, remove_fed_ban
)
from services.log_service import log_action

logger = structlog.get_logger()


async def fed_ban(
    bot: Bot,
    fed_id: str,
    user_id: int,
    banned_by: int,
    actor_name: str,
    target_name: str = "User",
    reason: str = "",
) -> int:
    """Ban a user from all chats in a federation. Returns count of chats affected."""
    await add_fed_ban(fed_id, user_id, banned_by, reason)
    chats = await get_fed_chats(fed_id)
    count = 0
    for chat_id in chats:
        try:
            await bot.ban_chat_member(chat_id, user_id)
            await log_action(
                bot, chat_id, "🌐 Fed Ban",
                actor_name=actor_name, actor_id=banned_by,
                target_name=target_name, target_id=user_id,
                reason=reason,
            )
            count += 1
        except TelegramError as e:
            logger.warning("Fed ban failed in chat", chat_id=chat_id, error=str(e))
    return count


async def fed_unban(
    bot: Bot,
    fed_id: str,
    user_id: int,
    unbanned_by: int,
    actor_name: str,
    target_name: str = "User",
) -> int:
    """Unban a user from all chats in a federation."""
    removed = await remove_fed_ban(fed_id, user_id)
    if not removed:
        return 0
    chats = await get_fed_chats(fed_id)
    count = 0
    for chat_id in chats:
        try:
            await bot.unban_chat_member(chat_id, user_id, only_if_banned=True)
            count += 1
        except TelegramError:
            pass
    return count
