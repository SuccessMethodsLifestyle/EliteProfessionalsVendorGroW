"""ConversationHandler: collect and save goodbye message text."""
from __future__ import annotations

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes, ConversationHandler,
    MessageHandler, filters,
)

from config.constants import AWAIT_GOODBYE_TEXT, SET
from database.models.group import set_field
from keyboards.main_menu import main_menu_keyboard


async def start_goodbye_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "Send the new goodbye message. Supported variables:\n"
        "{name} {mention} {username} {id} {chat}\n\n/cancel to abort."
    )
    context.user_data["goodbye_chat"] = update.effective_chat.id
    return AWAIT_GOODBYE_TEXT


async def receive_goodbye_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    chat_id = context.user_data.get("goodbye_chat", update.effective_chat.id)
    await set_field(chat_id, "goodbye_text", update.message.text)
    await update.message.reply_text(
        "✅ Goodbye message saved!", reply_markup=main_menu_keyboard()
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


def build() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(start_goodbye_edit, pattern=f"^{SET}:goodbye:edit$")],
        states={
            AWAIT_GOODBYE_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_goodbye_text)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )
