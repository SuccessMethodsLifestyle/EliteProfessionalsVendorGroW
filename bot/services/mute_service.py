"""Mute and unmute service using ChatPermissions."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from telegram import Bot, ChatPermissions
from telegram.error import TelegramError

from services.log_service import log_action

_NO_PERMISSIONS = ChatPermissions(
    can_send_messages=False,
    can_send_audios=False,
    can_send_documents=False,
    can_send_photos=False,
    can_send_videos=False,
    can_send_video_notes=False,
    can_send_voice_notes=False,
    can_send_polls=False,
    can_send_other_messages=False,
    can_add_web_page_previews=False,
)

_ALL_PERMISSIONS = ChatPermissions(
    can_send_messages=True,
    can_send_audios=True,
    can_send_documents=True,
    can_send_photos=True,
    can_send_videos=True,
    can_send_video_notes=True,
    can_send_voice_notes=True,
    can_send_polls=True,
    can_send_other_messages=True,
    can_add_web_page_previews=True,
)


async def mute_user(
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
        await bot.restrict_chat_member(
            chat_id, user_id, _NO_PERMISSIONS, until_date=until_date
        )
        dur_str = _fmt(duration)
        await log_action(
            bot, chat_id,
            action=f"🔇 Mute ({dur_str})",
            actor_name=actor_name, actor_id=actor_id,
            target_name=target_name, target_id=user_id,
            reason=reason,
        )
        return True
    except TelegramError:
        return False


async def unmute_user(
    bot: Bot,
    chat_id: int,
    user_id: int,
    actor_name: str,
    actor_id: int,
    target_name: str = "User",
) -> bool:
    try:
        await bot.restrict_chat_member(chat_id, user_id, _ALL_PERMISSIONS)
        await log_action(
            bot, chat_id,
            action="🔊 Unmute",
            actor_name=actor_name, actor_id=actor_id,
            target_name=target_name, target_id=user_id,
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
