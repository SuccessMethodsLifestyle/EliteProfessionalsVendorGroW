"""Permission checking helpers."""
from __future__ import annotations

from telegram import Bot, Chat, ChatMember

from config.settings import config


async def get_member(bot: Bot, chat_id: int, user_id: int) -> ChatMember | None:
    try:
        return await bot.get_chat_member(chat_id, user_id)
    except Exception:
        return None


async def is_chat_admin(bot: Bot, chat_id: int, user_id: int) -> bool:
    if user_id == config.OWNER_ID:
        return True
    member = await get_member(bot, chat_id, user_id)
    if member is None:
        return False
    return member.status in (ChatMember.ADMINISTRATOR, ChatMember.OWNER)


async def can_restrict(bot: Bot, chat_id: int, user_id: int) -> bool:
    member = await get_member(bot, chat_id, user_id)
    if member is None:
        return False
    if member.status == ChatMember.OWNER:
        return True
    if member.status == ChatMember.ADMINISTRATOR:
        return bool(getattr(member, "can_restrict_members", False))
    return False


async def can_promote(bot: Bot, chat_id: int, user_id: int) -> bool:
    member = await get_member(bot, chat_id, user_id)
    if member is None:
        return False
    if member.status == ChatMember.OWNER:
        return True
    if member.status == ChatMember.ADMINISTRATOR:
        return bool(getattr(member, "can_promote_members", False))
    return False


async def bot_can_restrict(bot: Bot, chat_id: int) -> bool:
    bot_member = await get_member(bot, chat_id, bot.id)
    if bot_member is None:
        return False
    if bot_member.status == ChatMember.OWNER:
        return True
    return bool(getattr(bot_member, "can_restrict_members", False))
