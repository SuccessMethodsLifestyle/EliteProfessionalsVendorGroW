"""
Entry point for the Telegram Group Moderation Bot.

Start-up sequence:
1. Load config from .env
2. Initialise SQLite database and run migrations
3. Build the PTB Application
4. Register all handlers in priority order
5. Start polling (or webhook if WEBHOOK_URL is set)
"""
from __future__ import annotations

import logging
import os
import sys

import structlog
from telegram import Update
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

# ── Bootstrap sys.path so relative imports work when run as `python main.py` ─
sys.path.insert(0, os.path.dirname(__file__))

from config.settings import config
from database.connection import close_connection
from database.migrations import run_migrations

# Handlers
from handlers.commands import help_command, panel_command, start
from handlers.moderation import (
    ban, delete_message, kick, mute, unmute, unban, unwarn, warn,
)
from handlers.group_settings import (
    get_note_command, list_notes_command, pin_message, rules, unpin_message,
)
from handlers.admin_tools import demote, export, list_admins, promote, stats
from handlers.welcome_goodbye import on_member_left, on_new_member
from handlers.message_processor import process_message
from handlers.callback_router import handle_awaiting_text, route
from handlers.error_handler import error_handler

# Conversations
from conversations.set_welcome import build as build_welcome_conv
from conversations.set_goodbye import build as build_goodbye_conv
from conversations.set_rules import build as build_rules_conv
from conversations.set_note import build as build_note_conv
from conversations.broadcast_compose import build as build_broadcast_conv


# ── Logging setup ─────────────────────────────────────────────────────────────
structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
)
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
# Silence overly verbose PTB logs
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)


# ── Application factory ───────────────────────────────────────────────────────
def build_application() -> Application:
    app = (
        ApplicationBuilder()
        .token(config.BOT_TOKEN)
        .build()
    )
    return app


def register_handlers(app: Application) -> None:
    """Register all handlers in priority order."""

    # ── 1. ConversationHandlers (highest priority) ──────────────────────────
    app.add_handler(build_welcome_conv(),   group=0)
    app.add_handler(build_goodbye_conv(),   group=0)
    app.add_handler(build_rules_conv(),     group=0)
    app.add_handler(build_note_conv(),      group=0)
    app.add_handler(build_broadcast_conv(), group=0)

    # ── 2. Slash command handlers ────────────────────────────────────────────
    app.add_handler(CommandHandler("start",   start),          group=1)
    app.add_handler(CommandHandler("help",    help_command),    group=1)
    app.add_handler(CommandHandler("panel",   panel_command),   group=1)

    # Moderation
    app.add_handler(CommandHandler("ban",     ban),             group=1)
    app.add_handler(CommandHandler("unban",   unban),           group=1)
    app.add_handler(CommandHandler("kick",    kick),            group=1)
    app.add_handler(CommandHandler("mute",    mute),            group=1)
    app.add_handler(CommandHandler("unmute",  unmute),          group=1)
    app.add_handler(CommandHandler("warn",    warn),            group=1)
    app.add_handler(CommandHandler("unwarn",  unwarn),          group=1)
    app.add_handler(CommandHandler("del",     delete_message),  group=1)

    # Group settings
    app.add_handler(CommandHandler("rules",   rules),           group=1)
    app.add_handler(CommandHandler("note",    get_note_command), group=1)
    app.add_handler(CommandHandler("notes",   list_notes_command), group=1)
    app.add_handler(CommandHandler("pin",     pin_message),     group=1)
    app.add_handler(CommandHandler("unpin",   unpin_message),   group=1)

    # Admin tools
    app.add_handler(CommandHandler("admins",  list_admins),     group=1)
    app.add_handler(CommandHandler("promote", promote),         group=1)
    app.add_handler(CommandHandler("demote",  demote),          group=1)
    app.add_handler(CommandHandler("stats",   stats),           group=1)
    app.add_handler(CommandHandler("export",  export),          group=1)

    # ── 3. Master CallbackQueryHandler ──────────────────────────────────────
    app.add_handler(CallbackQueryHandler(route), group=2)

    # ── 4. ChatMemberHandler (new/leaving members) ───────────────────────────
    app.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, on_new_member),
        group=3,
    )
    app.add_handler(
        MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, on_member_left),
        group=3,
    )

    # ── 5. Message processing pipeline (filters, anti-spam, notes) ───────────
    app.add_handler(
        MessageHandler(
            filters.ChatType.GROUPS & filters.ALL,
            process_message,
        ),
        group=4,
    )

    # ── 5b. Awaiting-text replies (admin text input after inline button prompts)
    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.ChatType.GROUPS,
            handle_awaiting_text,
        ),
        group=5,
    )

    # ── 6. Error handler ────────────────────────────────────────────────────
    app.add_error_handler(error_handler)


# ── Lifecycle hooks ───────────────────────────────────────────────────────────
async def post_init(application: Application) -> None:
    await run_migrations()
    logging.getLogger(__name__).info("Database migrations applied.")


async def post_shutdown(application: Application) -> None:
    await close_connection()
    logging.getLogger(__name__).info("Database connection closed.")


# ── Main ─────────────────────────────────────────────────────────────────────
def main() -> None:
    app = build_application()
    app.post_init = post_init          # type: ignore[assignment]
    app.post_shutdown = post_shutdown  # type: ignore[assignment]
    register_handlers(app)

    if config.WEBHOOK_URL:
        app.run_webhook(
            listen="0.0.0.0",
            port=config.WEBHOOK_PORT,
            url_path=config.BOT_TOKEN,
            webhook_url=f"{config.WEBHOOK_URL}/{config.BOT_TOKEN}",
            secret_token=config.WEBHOOK_SECRET or None,
            allowed_updates=Update.ALL_TYPES,
        )
    else:
        app.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True,
        )


if __name__ == "__main__":
    main()
