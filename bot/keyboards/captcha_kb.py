"""Captcha / verification management keyboards."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import CAP, CAPTCHA_BUTTON, CAPTCHA_MATH
from keyboards.shared import back_button, toggle_label


def verification_menu(group: dict) -> InlineKeyboardMarkup:
    captcha_type = group.get("captcha_type", CAPTCHA_BUTTON)
    timeout = group.get("captcha_timeout", 60)
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Captcha: {toggle_label(group.get('captcha_enabled'))}",
                callback_data=f"{CAP}:toggle",
            ),
        ],
        [
            InlineKeyboardButton(
                f"{'✅ ' if captcha_type == CAPTCHA_BUTTON else ''}Button",
                callback_data=f"{CAP}:type:{CAPTCHA_BUTTON}",
            ),
            InlineKeyboardButton(
                f"{'✅ ' if captcha_type == CAPTCHA_MATH else ''}Math",
                callback_data=f"{CAP}:type:{CAPTCHA_MATH}",
            ),
        ],
        [
            InlineKeyboardButton(f"⏱ Timeout: {timeout}s", callback_data=f"{CAP}:timeout:menu"),
        ],
        [back_button("main")],
    ])


def timeout_keyboard(current: int) -> InlineKeyboardMarkup:
    options = [30, 60, 120, 300]
    row = [
        InlineKeyboardButton(
            f"{'✅ ' if v == current else ''}{v}s",
            callback_data=f"{CAP}:timeout:set:{v}",
        )
        for v in options
    ]
    return InlineKeyboardMarkup([
        row,
        [InlineKeyboardButton("✏️ Custom", callback_data=f"{CAP}:timeout:custom")],
        [back_button("verification")],
    ])
