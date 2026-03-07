"""Handle new_chat_members and left_chat_member events."""
from __future__ import annotations

import asyncio

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from database.models.group import ensure_group, get_group
from database.models.stats import increment
from database.models.user import upsert_user
from services.captcha_service import send_captcha
from utils.formatters import substitute_vars


async def on_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    members = update.message.new_chat_members
    if not members:
        return

    await ensure_group(chat.id, chat.title or "")
    group = await get_group(chat.id)

    for member in members:
        if member.is_bot:
            continue

        await upsert_user(member)
        await increment(chat.id, "joins")

        # Delete the service message if configured
        if group.get("auto_delete_service"):
            try:
                await update.message.delete()
            except Exception:
                pass

        # Captcha check
        if group.get("captcha_enabled"):
            await send_captcha(context.bot, chat.id, member.id, member.full_name)
            continue

        # Welcome message
        if group.get("welcome_enabled") and group.get("welcome_text"):
            text = substitute_vars(group["welcome_text"], member, chat.title or "")
            await context.bot.send_message(
                chat.id, text, parse_mode=ParseMode.HTML
            )


async def on_member_left(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    member = update.message.left_chat_member
    if not member or member.is_bot:
        return

    await ensure_group(chat.id, chat.title or "")
    group = await get_group(chat.id)
    await increment(chat.id, "leaves")

    if group.get("auto_delete_service"):
        try:
            await update.message.delete()
        except Exception:
            pass

    if group.get("goodbye_enabled") and group.get("goodbye_text"):
        text = substitute_vars(group["goodbye_text"], member, chat.title or "")
        await context.bot.send_message(
            chat.id, text, parse_mode=ParseMode.HTML
        )
