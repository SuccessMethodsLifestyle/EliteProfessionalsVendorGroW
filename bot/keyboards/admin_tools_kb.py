"""Admin tools sub-menu keyboards."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import ADM, FED, NAV
from keyboards.shared import back_button


def admin_tools_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("👥 List Admins",   callback_data=f"{ADM}:admins"),
            InlineKeyboardButton("⬆️ Promote User",  callback_data=f"{ADM}:promote:start"),
        ],
        [
            InlineKeyboardButton("⬇️ Demote User",   callback_data=f"{ADM}:demote:start"),
            InlineKeyboardButton("🌐 Federation",    callback_data=f"{FED}:menu"),
        ],
        [
            InlineKeyboardButton("📊 Statistics",    callback_data=f"{ADM}:stats"),
            InlineKeyboardButton("📤 Export Members",callback_data=f"{ADM}:export"),
        ],
        [back_button("main")],
    ])


def federation_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🆕 Create Fed",  callback_data=f"{FED}:create"),
            InlineKeyboardButton("➕ Join Fed",    callback_data=f"{FED}:join"),
        ],
        [
            InlineKeyboardButton("➖ Leave Fed",   callback_data=f"{FED}:leave"),
            InlineKeyboardButton("ℹ️ Fed Info",   callback_data=f"{FED}:info"),
        ],
        [
            InlineKeyboardButton("🚫 Fed Ban",     callback_data=f"{FED}:ban:start"),
            InlineKeyboardButton("✅ Fed Unban",   callback_data=f"{FED}:unban:start"),
        ],
        [
            InlineKeyboardButton("📋 Fed Ban List",callback_data=f"{FED}:list"),
        ],
        [back_button("admin_tools")],
    ])
