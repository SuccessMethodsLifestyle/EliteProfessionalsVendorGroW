"""Handler decorators for access control."""
from __future__ import annotations

import functools
from typing import Callable

from telegram import Update
from telegram.ext import ContextTypes

from config.settings import config
from utils.permissions import is_chat_admin, bot_can_restrict


def group_only(func: Callable) -> Callable:
    """Reject the command if not used in a group/supergroup."""
    @functools.wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat = update.effective_chat
        if chat and chat.type not in ("group", "supergroup"):
            await update.effective_message.reply_text(
                "This command can only be used in groups."
            )
            return
        return await func(update, context)
    return wrapper


def admin_only(func: Callable) -> Callable:
    """Reject if the sender is not a group admin (or the bot owner)."""
    @functools.wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        chat = update.effective_chat
        if user is None or chat is None:
            return
        if not await is_chat_admin(context.bot, chat.id, user.id):
            msg = update.effective_message
            if msg:
                await msg.reply_text("You must be an admin to use this.")
            return
        return await func(update, context)
    return wrapper


def owner_only(func: Callable) -> Callable:
    """Only the bot owner (OWNER_ID) can use this."""
    @functools.wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user is None or user.id != config.OWNER_ID:
            return
        return await func(update, context)
    return wrapper


def bot_admin_required(func: Callable) -> Callable:
    """Check that the bot has admin rights with restrict_members before proceeding."""
    @functools.wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat = update.effective_chat
        if chat and not await bot_can_restrict(context.bot, chat.id):
            msg = update.effective_message
            if msg:
                await msg.reply_text(
                    "I need admin rights with 'Restrict members' permission."
                )
            return
        return await func(update, context)
    return wrapper
