"""Admin tools slash command handlers: admins, promote, demote, stats, export."""
from __future__ import annotations

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from services.export_service import export_members
from services.stats_service import format_stats
from utils.decorators import admin_only, group_only
from utils.formatters import mention_html


@group_only
@admin_only
async def list_admins(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    admins = await context.bot.get_chat_administrators(update.effective_chat.id)
    lines = []
    for a in admins:
        u = a.user
        title = getattr(a, "custom_title", "") or a.status
        name = mention_html(u.id, u.full_name)
        lines.append(f"• {name} — <i>{title}</i>")
    await update.message.reply_html(
        "<b>👥 Group Admins</b>\n" + "\n".join(lines)
    )


@group_only
@admin_only
async def promote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user to promote them.")
        return
    title = " ".join(context.args or [])
    try:
        await context.bot.promote_chat_member(
            update.effective_chat.id, target.id,
            can_manage_chat=True,
            can_delete_messages=True,
            can_restrict_members=True,
            can_pin_messages=True,
        )
        if title:
            await context.bot.set_chat_administrator_custom_title(
                update.effective_chat.id, target.id, title
            )
        await update.message.reply_html(f"⬆️ {mention_html(target.id, target.full_name)} promoted.")
    except Exception as e:
        await update.message.reply_text(f"Failed to promote: {e}")


@group_only
@admin_only
async def demote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("Reply to a user to demote them.")
        return
    try:
        await context.bot.promote_chat_member(
            update.effective_chat.id, target.id,
            can_manage_chat=False,
            can_delete_messages=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_promote_members=False,
        )
        await update.message.reply_html(f"⬇️ {mention_html(target.id, target.full_name)} demoted.")
    except Exception as e:
        await update.message.reply_text(f"Failed to demote: {e}")


@group_only
@admin_only
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = await format_stats(context.bot, update.effective_chat.id)
    await update.message.reply_html(text)


@group_only
@admin_only
async def export(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Generating export…")
    doc = await export_members(context.bot, update.effective_chat.id)
    await update.message.reply_document(doc, caption="Member export")
