"""Moderation sub-menu keyboards."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import MOD, NAV
from keyboards.shared import back_button


def moderation_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🚫 Ban",        callback_data=f"{MOD}:ban:start"),
            InlineKeyboardButton("⏳ Temp Ban",   callback_data=f"{MOD}:tempban:start"),
            InlineKeyboardButton("✅ Unban",      callback_data=f"{MOD}:unban:start"),
        ],
        [
            InlineKeyboardButton("👢 Kick",       callback_data=f"{MOD}:kick:start"),
            InlineKeyboardButton("🔇 Mute",       callback_data=f"{MOD}:mute:start"),
            InlineKeyboardButton("🔊 Unmute",     callback_data=f"{MOD}:unmute:start"),
        ],
        [
            InlineKeyboardButton("⚠️ Warn",       callback_data=f"{MOD}:warn:start"),
            InlineKeyboardButton("✏️ Unwarn",     callback_data=f"{MOD}:unwarn:start"),
            InlineKeyboardButton("🗑️ Clear Warns",callback_data=f"{MOD}:clearwarns:start"),
        ],
        [
            InlineKeyboardButton("🗑️ Del Message", callback_data=f"{MOD}:delete:start"),
            InlineKeyboardButton("📵 Restrict",    callback_data=f"{MOD}:restrict:start"),
            InlineKeyboardButton("🐢 Slow Mode",   callback_data=f"{MOD}:slowmode:start"),
        ],
        [back_button("main")],
    ])


def slow_mode_keyboard() -> InlineKeyboardMarkup:
    options = [("Off", 0), ("5s", 5), ("10s", 10), ("30s", 30), ("1m", 60), ("5m", 300)]
    rows = []
    row = []
    for label, val in options:
        row.append(InlineKeyboardButton(label, callback_data=f"{MOD}:slowmode:set:{val}"))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([back_button("moderation")])
    return InlineKeyboardMarkup(rows)


def duration_keyboard(action: str, back: str = "moderation") -> InlineKeyboardMarkup:
    options = [("30m", "30m"), ("1h", "1h"), ("6h", "6h"), ("12h", "12h"),
               ("1d", "1d"), ("7d", "7d"), ("Permanent", "permanent")]
    rows = []
    row = []
    for label, val in options:
        row.append(InlineKeyboardButton(label, callback_data=f"{MOD}:{action}:dur:{val}"))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([back_button(back)])
    return InlineKeyboardMarkup(rows)
