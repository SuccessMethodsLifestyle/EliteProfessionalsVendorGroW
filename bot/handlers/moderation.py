"""Slash-command moderation handlers: ban, kick, mute, warn, delete."""
from __future__ import annotations

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from database.models.warn import clear_warns, get_warns, remove_warn
from services.ban_service import ban_user, kick_user, unban_user
from services.mute_service import mute_user, unmute_user
from services.warn_service import warn_user
from utils.decorators import admin_only, bot_admin_required, group_only
from utils.formatters import format_user
from utils.time_parser import parse_duration


def _parse_args(context, update):
    """Return (target_user, duration_str, reason) from args + reply."""
    reply = update.message.reply_to_message
    args = context.args or []
    target = None
    duration_str = ""
    reason = ""

    if reply:
        target = reply.from_user
        if args:
            duration_str = args[0] if parse_duration(args[0]) is not None else ""
            reason = " ".join(args[1:] if duration_str else args)
    return target, duration_str, reason


@group_only
@admin_only
@bot_admin_required
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target, dur_str, reason = _parse_args(context, update)
    if not target:
        await update.message.reply_text("Reply to a user's message to ban them.")
        return
    duration = parse_duration(dur_str) if dur_str else None
    actor = update.effective_user
    ok = await ban_user(
        context.bot, update.effective_chat.id, target.id,
        actor.full_name, actor.id, target.full_name, reason, duration,
    )
    if ok:
        await update.message.reply_html(f"🚫 {format_user(target)} has been banned.")
    else:
        await update.message.reply_text("Failed to ban user.")


@group_only
@admin_only
@bot_admin_required
async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user's message to unban them.")
        return
    actor = update.effective_user
    ok = await unban_user(
        context.bot, update.effective_chat.id, target.id,
        actor.full_name, actor.id, target.full_name,
    )
    if ok:
        await update.message.reply_html(f"✅ {format_user(target)} has been unbanned.")
    else:
        await update.message.reply_text("Failed to unban user.")


@group_only
@admin_only
@bot_admin_required
async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user's message to kick them.")
        return
    actor = update.effective_user
    reason = " ".join(context.args or [])
    ok = await kick_user(
        context.bot, update.effective_chat.id, target.id,
        actor.full_name, actor.id, target.full_name, reason,
    )
    if ok:
        await update.message.reply_html(f"👢 {format_user(target)} has been kicked.")
    else:
        await update.message.reply_text("Failed to kick user.")


@group_only
@admin_only
@bot_admin_required
async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target, dur_str, reason = _parse_args(context, update)
    if not target:
        await update.message.reply_text("Reply to a user's message to mute them.")
        return
    duration = parse_duration(dur_str) if dur_str else None
    actor = update.effective_user
    ok = await mute_user(
        context.bot, update.effective_chat.id, target.id,
        actor.full_name, actor.id, target.full_name, reason, duration,
    )
    if ok:
        await update.message.reply_html(f"🔇 {format_user(target)} has been muted.")
    else:
        await update.message.reply_text("Failed to mute user.")


@group_only
@admin_only
@bot_admin_required
async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user's message to unmute them.")
        return
    actor = update.effective_user
    ok = await unmute_user(
        context.bot, update.effective_chat.id, target.id,
        actor.full_name, actor.id, target.full_name,
    )
    if ok:
        await update.message.reply_html(f"🔊 {format_user(target)} has been unmuted.")
    else:
        await update.message.reply_text("Failed to unmute user.")


@group_only
@admin_only
async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user's message to warn them.")
        return
    actor = update.effective_user
    reason = " ".join(context.args or [])
    count, max_w, triggered = await warn_user(
        context.bot, update.effective_chat.id, target.id,
        actor.id, actor.full_name, target.full_name, reason,
    )
    if triggered:
        await update.message.reply_html(
            f"⚠️ {format_user(target)} has been warned ({count}/{max_w}). Action triggered!"
        )
    else:
        await update.message.reply_html(
            f"⚠️ {format_user(target)} has been warned ({count}/{max_w})."
        )


@group_only
@admin_only
async def unwarn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user's message to remove their latest warn.")
        return
    warns = await get_warns(update.effective_chat.id, target.id)
    if not warns:
        await update.message.reply_html(f"{format_user(target)} has no warns.")
        return
    await remove_warn(warns[-1]["id"])
    await update.message.reply_html(f"✏️ Removed one warn from {format_user(target)}.")


@group_only
@admin_only
async def delete_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message.reply_to_message:
        await update.message.reply_text("Reply to the message you want to delete.")
        return
    try:
        await update.message.reply_to_message.delete()
        await update.message.delete()
    except Exception:
        await update.message.reply_text("Failed to delete message.")
