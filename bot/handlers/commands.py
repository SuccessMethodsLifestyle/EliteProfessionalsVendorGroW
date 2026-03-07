"""Slash command entry points."""
from __future__ import annotations

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from keyboards.main_menu import main_menu_keyboard


HELP_TEXT = """
<b>🤖 Moderation Bot Commands</b>

<b>Admin Panel</b>
/panel — Open the full inline admin panel

<b>Moderation</b>
/ban [@user] [duration] [reason] — Ban a user
/unban [@user] — Unban a user
/kick [@user] [reason] — Kick a user
/mute [@user] [duration] [reason] — Mute a user
/unmute [@user] — Unmute a user
/warn [@user] [reason] — Warn a user
/unwarn [@user] — Remove one warn
/del — Delete replied-to message

<b>Group</b>
/rules — Show group rules
/note [key] — Get a saved note
/notes — List all saved notes
/pin — Pin replied-to message
/unpin — Unpin last message

<b>Admin Tools</b>
/admins — List group admins
/promote [@user] [title] — Promote user
/demote [@user] — Demote user
/stats — Show group statistics
/export — Export member list

All functions are also available via /panel → inline buttons.
"""


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    chat = update.effective_chat
    if chat and chat.type in ("group", "supergroup"):
        await update.message.reply_text(
            "Use /panel to open the admin control panel.",
            reply_markup=main_menu_keyboard(),
        )
    else:
        await update.message.reply_html(
            f"👋 Hi {user.mention_html()}!\n\n"
            "I'm a group moderation bot. Add me to a group and use /panel to get started.\n\n"
            + HELP_TEXT
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_html(HELP_TEXT)


async def panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🏠 <b>Admin Panel</b>\nSelect a category:",
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(),
    )
