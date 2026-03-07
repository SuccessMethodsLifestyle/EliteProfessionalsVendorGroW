"""Ban, unban, and kick service."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from telegram import Bot
from telegram.error import TelegramError

from database.models.stats import increment
from services.log_service import log_action


async def ban_user(
    bot: Bot,
    chat_id: int,
    user_id: int,
    actor_name: str,
    actor_id: int,
    target_name: str = "User",
    reason: str = "",
    duration: timedelta | None = None,
) -> bool:
    until_date = None
    if duration:
        until_date = datetime.now(tz=timezone.utc) + duration
    try:
        await bot.ban_chat_member(chat_id, user_id, until_date=until_date)
        await increment(chat_id, "bans")
        await log_action(
            bot, chat_id,
            action="🚫 Ban" + (f" ({_fmt(duration)})" if duration else " (permanent)"),
            actor_name=actor_name, actor_id=actor_id,
            target_name=target_name, target_id=user_id,
            reason=reason,
        )
        return True
    except TelegramError:
        return False


async def unban_user(
    bot: Bot,
    chat_id: int,
    user_id: int,
    actor_name: str,
    actor_id: int,
    target_name: str = "User",
) -> bool:
    try:
        await bot.unban_chat_member(chat_id, user_id, only_if_banned=True)
        await log_action(
            bot, chat_id,
            action="✅ Unban",
            actor_name=actor_name, actor_id=actor_id,
            target_name=target_name, target_id=user_id,
        )
        return True
    except TelegramError:
        return False


async def kick_user(
    bot: Bot,
    chat_id: int,
    user_id: int,
    actor_name: str,
    actor_id: int,
    target_name: str = "User",
    reason: str = "",
) -> bool:
    """Kick = ban then immediately unban."""
    try:
        await bot.ban_chat_member(chat_id, user_id)
        await bot.unban_chat_member(chat_id, user_id, only_if_banned=True)
        await log_action(
            bot, chat_id,
            action="👢 Kick",
            actor_name=actor_name, actor_id=actor_id,
            target_name=target_name, target_id=user_id,
            reason=reason,
        )
        return True
    except TelegramError:
        return False


def _fmt(td: timedelta | None) -> str:
    if td is None:
        return "permanent"
    total = int(td.total_seconds())
    parts = []
    for unit, secs in [("d", 86400), ("h", 3600), ("m", 60), ("s", 1)]:
        if total >= secs:
            parts.append(f"{total // secs}{unit}")
            total %= secs
    return "".join(parts) or "0s"
