"""ConversationHandler: compose and confirm a broadcast message."""
from __future__ import annotations

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes, ConversationHandler,
    MessageHandler, filters,
)

from config.constants import AWAIT_BROADCAST_CONFIRM, AWAIT_BROADCAST_MSG, SET
from keyboards.shared import confirm_keyboard
from services.broadcast_service import broadcast


async def start_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "📣 Send the message to broadcast to all groups.\n\n/cancel to abort."
    )
    return AWAIT_BROADCAST_MSG


async def receive_broadcast_msg(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["broadcast_msg"] = update.message
    await update.message.reply_text(
        "Broadcast this message to all groups?",
        reply_markup=confirm_keyboard("broadcast_send"),
    )
    return AWAIT_BROADCAST_CONFIRM


async def confirm_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    if "no" in query.data:
        await query.edit_message_text("❌ Broadcast cancelled.")
        return ConversationHandler.END
    msg = context.user_data.get("broadcast_msg")
    if msg:
        ok, fail = await broadcast(context.bot, msg)
        await query.edit_message_text(f"📣 Broadcast done: {ok} sent, {fail} failed.")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


def build() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(start_broadcast, pattern=f"^{SET}:broadcast:start$")],
        states={
            AWAIT_BROADCAST_MSG:     [MessageHandler(filters.ALL & ~filters.COMMAND, receive_broadcast_msg)],
            AWAIT_BROADCAST_CONFIRM: [CallbackQueryHandler(confirm_broadcast, pattern=r"^CFM:")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )
