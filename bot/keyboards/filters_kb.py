"""Filter management keyboards."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import FLT, MediaFlag, MEDIA_FLAG_LABELS
from keyboards.shared import back_button, toggle_label


def filters_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"📋 Blacklist: {toggle_label(group.get('blacklist_enabled'))}",
                callback_data=f"{FLT}:blacklist:menu",
            ),
        ],
        [
            InlineKeyboardButton(
                f"🔗 Link Filter: {toggle_label(group.get('link_filter_enabled'))}",
                callback_data=f"{FLT}:link:menu",
            ),
        ],
        [
            InlineKeyboardButton(
                f"💦 Anti-Flood: {toggle_label(group.get('antiflood_enabled'))}",
                callback_data=f"{FLT}:flood:menu",
            ),
        ],
        [
            InlineKeyboardButton(
                f"🔁 Anti-Spam: {toggle_label(group.get('antispam_enabled'))}",
                callback_data=f"{FLT}:spam:toggle",
            ),
        ],
        [
            InlineKeyboardButton("🖼️ Media Filters", callback_data=f"{FLT}:media:menu"),
        ],
        [
            InlineKeyboardButton(
                f"➡️ Forward Filter: {toggle_label(group.get('forward_filter'))}",
                callback_data=f"{FLT}:forward:toggle",
            ),
            InlineKeyboardButton(
                f"👤 Username Filter: {toggle_label(group.get('username_filter'))}",
                callback_data=f"{FLT}:username:toggle",
            ),
        ],
        [back_button("main")],
    ])


def blacklist_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Toggle: {toggle_label(group.get('blacklist_enabled'))}",
                callback_data=f"{FLT}:blacklist:toggle",
            ),
        ],
        [
            InlineKeyboardButton("➕ Add Word",    callback_data=f"{FLT}:blacklist:add"),
            InlineKeyboardButton("➖ Remove Word", callback_data=f"{FLT}:blacklist:remove"),
            InlineKeyboardButton("📜 List Words",  callback_data=f"{FLT}:blacklist:list"),
        ],
        [back_button("filters")],
    ])


def link_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Toggle: {toggle_label(group.get('link_filter_enabled'))}",
                callback_data=f"{FLT}:link:toggle",
            ),
        ],
        [
            InlineKeyboardButton("✏️ Edit Whitelist", callback_data=f"{FLT}:link:whitelist"),
        ],
        [back_button("filters")],
    ])


def flood_menu(group: dict) -> InlineKeyboardMarkup:
    rate = group.get("flood_rate", 5)
    window = group.get("flood_window", 10)
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Toggle: {toggle_label(group.get('antiflood_enabled'))}",
                callback_data=f"{FLT}:flood:toggle",
            ),
        ],
        [
            InlineKeyboardButton(f"Rate: {rate} msgs", callback_data=f"{FLT}:flood:rate"),
            InlineKeyboardButton(f"Window: {window}s",  callback_data=f"{FLT}:flood:window"),
        ],
        [back_button("filters")],
    ])


def media_filters_keyboard(flags: int) -> InlineKeyboardMarkup:
    rows = []
    items = list(MEDIA_FLAG_LABELS.items())
    for i in range(0, len(items), 2):
        row = []
        for flag, label in items[i:i+2]:
            enabled = bool(flags & flag)
            row.append(
                InlineKeyboardButton(
                    f"{toggle_label(enabled)} {label}",
                    callback_data=f"{FLT}:media:toggle:{flag.value}",
                )
            )
        rows.append(row)
    rows.append([back_button("filters")])
    return InlineKeyboardMarkup(rows)
