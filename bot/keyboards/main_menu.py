"""Root admin panel keyboard."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import NAV


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔨 Moderation",     callback_data=f"{NAV}:moderation"),
            InlineKeyboardButton("⚙️ Group Settings", callback_data=f"{NAV}:group_settings"),
        ],
        [
            InlineKeyboardButton("🚫 Filters",        callback_data=f"{NAV}:filters"),
            InlineKeyboardButton("🔐 Verification",   callback_data=f"{NAV}:verification"),
        ],
        [
            InlineKeyboardButton("🛡️ Admin Tools",   callback_data=f"{NAV}:admin_tools"),
            InlineKeyboardButton("📋 Settings",       callback_data=f"{NAV}:settings"),
        ],
    ])
