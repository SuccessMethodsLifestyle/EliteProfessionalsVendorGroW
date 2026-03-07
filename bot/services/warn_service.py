"""Warn accumulation and threshold-triggered auto-action."""
from __future__ import annotations

from datetime import timedelta

from telegram import Bot

from database.models.group import get_group
from database.models.warn import add_warn, clear_warns
from services.ban_service import ban_user, kick_user
from services.log_service import log_action
from services.mute_service import mute_user


async def warn_user(
    bot: Bot,
    chat_id: int,
    user_id: int,
    warned_by: int,
    actor_name: str,
    target_name: str = "User",
    reason: str = "",
) -> tuple[int, int, bool]:
    """
    Add a warn. Returns (warn_count, max_warns, threshold_triggered).
    If threshold is hit, auto-action is executed.
    """
    group = await get_group(chat_id)
    max_warns = group.get("max_warns", 3)
    warn_action = group.get("warn_action", "ban")

    count = await add_warn(chat_id, user_id, warned_by, reason)
    triggered = count >= max_warns

    await log_action(
        bot, chat_id,
        action=f"⚠️ Warn ({count}/{max_warns})",
        actor_name=actor_name, actor_id=warned_by,
        target_name=target_name, target_id=user_id,
        reason=reason,
    )

    if triggered:
        await clear_warns(chat_id, user_id)
        if warn_action == "ban":
            await ban_user(bot, chat_id, user_id, "AutoMod", bot.id, target_name, "Max warns reached")
        elif warn_action == "kick":
            await kick_user(bot, chat_id, user_id, "AutoMod", bot.id, target_name, "Max warns reached")
        elif warn_action == "mute":
            await mute_user(
                bot, chat_id, user_id, "AutoMod", bot.id, target_name,
                "Max warns reached", timedelta(hours=24),
            )

    return count, max_warns, triggered
