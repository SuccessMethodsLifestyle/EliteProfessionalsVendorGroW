"""Generic paginated list keyboard builder."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import NAV


def paginated_keyboard(
    items: list[str],
    callback_prefix: str,
    page: int = 0,
    page_size: int = 10,
    back_target: str = "main",
) -> tuple[InlineKeyboardMarkup, str]:
    """
    Build a paginated inline keyboard for a list of items.
    Returns (keyboard, text_listing).
    """
    total = len(items)
    start = page * page_size
    end = min(start + page_size, total)
    page_items = items[start:end]

    text_lines = [f"{i+1+start}. {item}" for i, item in enumerate(page_items)]
    text = "\n".join(text_lines) if text_lines else "None"

    nav_row = []
    if page > 0:
        nav_row.append(
            InlineKeyboardButton("⬅️ Prev", callback_data=f"{callback_prefix}:page:{page-1}")
        )
    if end < total:
        nav_row.append(
            InlineKeyboardButton("➡️ Next", callback_data=f"{callback_prefix}:page:{page+1}")
        )

    rows = []
    if nav_row:
        rows.append(nav_row)
    rows.append([InlineKeyboardButton("« Back", callback_data=f"{NAV}:back:{back_target}")])

    return InlineKeyboardMarkup(rows), text
