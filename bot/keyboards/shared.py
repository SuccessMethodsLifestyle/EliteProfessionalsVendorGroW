"""Shared reusable inline keyboard buttons."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import NAV, CFM


def back_button(target: str = "main") -> InlineKeyboardButton:
    return InlineKeyboardButton("« Back", callback_data=f"{NAV}:back:{target}")


def back_row(target: str = "main") -> list[list[InlineKeyboardButton]]:
    return [[back_button(target)]]


def confirm_keyboard(action: str, target_id: int = 0) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Confirm", callback_data=f"{CFM}:yes:{action}:{target_id}"),
            InlineKeyboardButton("❌ Cancel",  callback_data=f"{CFM}:no:{action}:{target_id}"),
        ]
    ])


def toggle_label(enabled: bool) -> str:
    return "✅" if enabled else "❌"
