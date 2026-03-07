"""Global async error handler."""
from __future__ import annotations

import structlog
from telegram import Update
from telegram.ext import ContextTypes

logger = structlog.get_logger()


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(
        "Unhandled exception",
        update=str(update)[:200],
        error=str(context.error),
        exc_info=context.error,
    )
