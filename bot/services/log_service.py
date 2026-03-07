"""Send structured moderation log messages to the configured log channel."""
from __future__ import annotations

import structlog
from telegram import Bot
from telegram.constants import ParseMode

from database.models.group import get_group

logger = structlog.get_logger()


async def log_action(
    bot: Bot,
    chat_id: int,
    action: str,
    actor_name: str,
    actor_id: int,
    target_name: str | None = None,
    target_id: int | None = None,
    reason: str = "",
    extra: str = "",
) -> None:
    """Post a moderation event to the log channel if configured."""
    group = await get_group(chat_id)
    log_channel = group.get("log_channel_id")
    if not log_channel:
        return

    lines = [f"<b>Action:</b> {action}"]
    lines.append(f"<b>By:</b> <a href='tg://user?id={actor_id}'>{actor_name}</a>")
    if target_id and target_name:
        lines.append(
            f"<b>Target:</b> <a href='tg://user?id={target_id}'>{target_name}</a> [<code>{target_id}</code>]"
        )
    if reason:
        lines.append(f"<b>Reason:</b> {reason}")
    if extra:
        lines.append(extra)

    text = "\n".join(lines)
    try:
        await bot.send_message(log_channel, text, parse_mode=ParseMode.HTML)
    except Exception as exc:
        logger.warning("Failed to post to log channel", error=str(exc))
