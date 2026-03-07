"""Export chat member list as a CSV document."""
from __future__ import annotations

import csv
import io
from datetime import datetime

from telegram import Bot, InputFile
from telegram.error import TelegramError


async def export_members(bot: Bot, chat_id: int) -> InputFile:
    """
    Attempt to build a CSV of chat administrators (full member export
    requires specific bot rights that most chats don't grant).
    Falls back to admins-only export.
    """
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["user_id", "username", "first_name", "last_name", "status"])

    admins = await bot.get_chat_administrators(chat_id)
    for member in admins:
        u = member.user
        writer.writerow([
            u.id,
            u.username or "",
            u.first_name or "",
            u.last_name or "",
            member.status,
        ])

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"members_{chat_id}_{timestamp}.csv"
    buf.seek(0)
    return InputFile(io.BytesIO(buf.getvalue().encode()), filename=filename)
