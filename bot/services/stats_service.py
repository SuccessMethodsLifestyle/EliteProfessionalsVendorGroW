"""Chat statistics aggregation and formatting."""
from __future__ import annotations

from telegram import Bot

from database.models.stats import get_stats


async def format_stats(bot: Bot, chat_id: int) -> str:
    rows = await get_stats(chat_id, days=7)
    if not rows:
        return "No statistics available yet."

    total_msgs = sum(r.get("messages", 0) for r in rows)
    total_joins = sum(r.get("joins", 0) for r in rows)
    total_leaves = sum(r.get("leaves", 0) for r in rows)
    total_bans = sum(r.get("bans", 0) for r in rows)

    lines = [
        "<b>📊 Group Statistics (last 7 days)</b>",
        f"💬 Messages: <b>{total_msgs}</b>",
        f"➕ Joins: <b>{total_joins}</b>",
        f"➖ Leaves: <b>{total_leaves}</b>",
        f"🚫 Bans: <b>{total_bans}</b>",
        "",
        "<b>Daily breakdown:</b>",
    ]
    for row in rows:
        lines.append(
            f"  {row['date']}: {row.get('messages', 0)} msgs, "
            f"{row.get('joins', 0)} joins, {row.get('bans', 0)} bans"
        )
    return "\n".join(lines)
