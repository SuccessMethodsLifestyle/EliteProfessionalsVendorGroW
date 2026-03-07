"""Group settings sub-menu keyboards."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import SET, NAV
from keyboards.shared import back_button, toggle_label


def group_settings_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"👋 Welcome: {toggle_label(group.get('welcome_enabled'))}",
                callback_data=f"{SET}:welcome:menu",
            ),
            InlineKeyboardButton(
                f"👋 Goodbye: {toggle_label(group.get('goodbye_enabled'))}",
                callback_data=f"{SET}:goodbye:menu",
            ),
        ],
        [
            InlineKeyboardButton("📜 Rules",       callback_data=f"{SET}:rules:menu"),
            InlineKeyboardButton("📝 Notes/FAQ",   callback_data=f"{SET}:notes:menu"),
        ],
        [
            InlineKeyboardButton("📌 Pin Message",   callback_data=f"{SET}:pin"),
            InlineKeyboardButton("📍 Unpin Message", callback_data=f"{SET}:unpin"),
        ],
        [
            InlineKeyboardButton("📣 Broadcast",   callback_data=f"{SET}:broadcast:start"),
        ],
        [back_button("main")],
    ])


def welcome_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Toggle: {toggle_label(group.get('welcome_enabled'))}",
                callback_data=f"{SET}:welcome:toggle",
            ),
        ],
        [
            InlineKeyboardButton("✏️ Edit Text",   callback_data=f"{SET}:welcome:edit"),
            InlineKeyboardButton("👁️ Preview",     callback_data=f"{SET}:welcome:preview"),
        ],
        [back_button("group_settings")],
    ])


def goodbye_menu(group: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Toggle: {toggle_label(group.get('goodbye_enabled'))}",
                callback_data=f"{SET}:goodbye:toggle",
            ),
        ],
        [
            InlineKeyboardButton("✏️ Edit Text",   callback_data=f"{SET}:goodbye:edit"),
            InlineKeyboardButton("👁️ Preview",     callback_data=f"{SET}:goodbye:preview"),
        ],
        [back_button("group_settings")],
    ])


def rules_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📜 View Rules",  callback_data=f"{SET}:rules:view"),
            InlineKeyboardButton("✏️ Edit Rules",  callback_data=f"{SET}:rules:edit"),
            InlineKeyboardButton("🗑️ Clear Rules", callback_data=f"{SET}:rules:clear"),
        ],
        [back_button("group_settings")],
    ])


def notes_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📋 List Notes",  callback_data=f"{SET}:notes:list"),
            InlineKeyboardButton("➕ Add Note",    callback_data=f"{SET}:notes:add"),
            InlineKeyboardButton("➖ Delete Note", callback_data=f"{SET}:notes:delete"),
        ],
        [back_button("group_settings")],
    ])
