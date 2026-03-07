"""Settings panel keyboards with live toggle states."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import SET, NAV
from keyboards.shared import back_button, toggle_label


def settings_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"📢 Log Channel: {'Set' if group.get('log_channel_id') else 'Not set'}",
                callback_data=f"{SET}:log_channel",
            ),
        ],
        [
            InlineKeyboardButton(
                f"🗑️ Auto-del service msgs: {toggle_label(group.get('auto_delete_service'))}",
                callback_data=f"{SET}:auto_delete_service",
            ),
        ],
        [
            InlineKeyboardButton(
                f"Warn limit: {group.get('max_warns', 3)}",
                callback_data=f"{SET}:warn_limit",
            ),
            InlineKeyboardButton(
                f"Warn action: {group.get('warn_action', 'ban')}",
                callback_data=f"{SET}:warn_action",
            ),
        ],
        [
            InlineKeyboardButton("🌐 Language", callback_data=f"{SET}:language"),
        ],
        [
            InlineKeyboardButton("⚠️ Reset All Settings", callback_data=f"{SET}:reset_confirm"),
        ],
        [back_button("main")],
    ])


def warn_limit_keyboard(current: int) -> InlineKeyboardMarkup:
    options = [1, 2, 3, 5, 10]
    row = [
        InlineKeyboardButton(
            f"{'✅ ' if v == current else ''}{v}",
            callback_data=f"{SET}:warn_limit:set:{v}",
        )
        for v in options
    ]
    return InlineKeyboardMarkup([row, [back_button("settings")]])


def warn_action_keyboard(current: str) -> InlineKeyboardMarkup:
    options = ["ban", "kick", "mute"]
    row = [
        InlineKeyboardButton(
            f"{'✅ ' if v == current else ''}{v.title()}",
            callback_data=f"{SET}:warn_action:set:{v}",
        )
        for v in options
    ]
    return InlineKeyboardMarkup([row, [back_button("settings")]])


def language_keyboard(current: str) -> InlineKeyboardMarkup:
    options = [("🇬🇧 English", "en"), ("🇷🇺 Русский", "ru")]
    row = [
        InlineKeyboardButton(
            f"{'✅ ' if code == current else ''}{label}",
            callback_data=f"{SET}:language:set:{code}",
        )
        for label, code in options
    ]
    return InlineKeyboardMarkup([row, [back_button("settings")]])
