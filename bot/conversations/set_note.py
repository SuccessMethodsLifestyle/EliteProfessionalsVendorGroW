"""ConversationHandler: collect key and content for a new note."""
from __future__ import annotations

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes, ConversationHandler,
    MessageHandler, filters,
)

from config.constants import AWAIT_NOTE_CONTENT, AWAIT_NOTE_KEY, SET
from database.models.note import save_note
from keyboards.main_menu import main_menu_keyboard


async def start_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "Send the note keyword (single word).\n\n/cancel to abort."
    )
    context.user_data["note_chat"] = update.effective_chat.id
    return AWAIT_NOTE_KEY


async def receive_key(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    key = update.message.text.strip().split()[0].lower()
    context.user_data["note_key"] = key
    await update.message.reply_text(f"Key: #{key}\nNow send the note content.")
    return AWAIT_NOTE_CONTENT


async def receive_content(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    chat_id = context.user_data.get("note_chat", update.effective_chat.id)
    key = context.user_data.get("note_key", "")
    content = update.message.text or ""
    await save_note(chat_id, key, content, update.effective_user.id)
    await update.message.reply_text(f"✅ Note #{key} saved!", reply_markup=main_menu_keyboard())
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


def build() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(start_note, pattern=f"^{SET}:notes:add$")],
        states={
            AWAIT_NOTE_KEY:     [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_key)],
            AWAIT_NOTE_CONTENT: [MessageHandler(filters.ALL & ~filters.COMMAND, receive_content)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )
