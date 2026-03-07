"""Group settings slash command handlers: rules, notes, pin/unpin."""
from __future__ import annotations

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from database.models.group import get_group
from database.models.note import get_note, list_notes
from utils.decorators import admin_only, group_only


@group_only
async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    group = await get_group(update.effective_chat.id)
    text = group.get("rules_text", "")
    if text:
        await update.message.reply_html(f"<b>📜 Group Rules</b>\n\n{text}")
    else:
        await update.message.reply_text("No rules have been set for this group.")


@group_only
async def get_note_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Usage: /note <key>")
        return
    key = context.args[0].lower()
    note = await get_note(update.effective_chat.id, key)
    if note:
        await update.message.reply_html(note["content"])
    else:
        await update.message.reply_text(f"No note found for '{key}'.")


@group_only
async def list_notes_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    notes = await list_notes(update.effective_chat.id)
    if notes:
        await update.message.reply_html(
            "<b>📝 Saved Notes</b>\n" + "\n".join(f"• #{n}" for n in notes)
        )
    else:
        await update.message.reply_text("No notes saved for this group.")


@group_only
@admin_only
async def pin_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message.reply_to_message:
        await update.message.reply_text("Reply to a message to pin it.")
        return
    silent = "--silent" in (context.args or [])
    try:
        await update.message.reply_to_message.pin(disable_notification=silent)
    except Exception:
        await update.message.reply_text("Failed to pin message.")


@group_only
@admin_only
async def unpin_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        await update.effective_chat.unpin_message()
    except Exception:
        await update.message.reply_text("Failed to unpin message.")
