"""ConversationHandler: collect and save rules text."""
from __future__ import annotations

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes, ConversationHandler,
    MessageHandler, filters,
)

from config.constants import AWAIT_RULES_TEXT, SET
from database.models.group import set_field
from keyboards.main_menu import main_menu_keyboard


async def start_rules_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "Send the new rules text. HTML formatting supported.\n\n/cancel to abort."
    )
    context.user_data["rules_chat"] = update.effective_chat.id
    return AWAIT_RULES_TEXT


async def receive_rules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    chat_id = context.user_data.get("rules_chat", update.effective_chat.id)
    await set_field(chat_id, "rules_text", update.message.text)
    await update.message.reply_text("✅ Rules saved!", reply_markup=main_menu_keyboard())
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


def build() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(start_rules_edit, pattern=f"^{SET}:rules:edit$")],
        states={
            AWAIT_RULES_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_rules)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )
