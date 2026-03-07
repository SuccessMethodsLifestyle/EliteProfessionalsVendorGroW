"""Captcha challenge generation and scheduling."""
from __future__ import annotations

import random
import secrets
from datetime import datetime, timedelta, timezone

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode

from config.constants import CAP, CAPTCHA_BUTTON, CAPTCHA_MATH
from database.models.captcha import create_challenge, delete_challenge, get_challenge
from database.models.group import get_group
from utils.formatters import mention_html


async def send_captcha(
    bot: Bot, chat_id: int, user_id: int, user_name: str
) -> int | None:
    """Send the appropriate captcha challenge. Returns message_id or None."""
    group = await get_group(chat_id)
    captcha_type = group.get("captcha_type", CAPTCHA_BUTTON)
    timeout = group.get("captcha_timeout", 60)
    expires_at = datetime.now(tz=timezone.utc) + timedelta(seconds=timeout)

    if captcha_type == CAPTCHA_MATH:
        return await _send_math(bot, chat_id, user_id, user_name, expires_at)
    return await _send_button(bot, chat_id, user_id, user_name, expires_at)


async def _send_button(
    bot: Bot, chat_id: int, user_id: int, user_name: str, expires_at: datetime
) -> int | None:
    token = secrets.token_hex(8)
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("✅ I'm not a robot", callback_data=f"{CAP}:verify:{user_id}:{token}")]]
    )
    text = (
        f"👋 Welcome, {mention_html(user_id, user_name)}!\n"
        f"Please verify you're human by pressing the button below.\n"
        f"⏳ You have {_fmt_secs(int((expires_at - datetime.now(tz=timezone.utc)).total_seconds()))} to verify."
    )
    msg = await bot.send_message(chat_id, text, reply_markup=keyboard, parse_mode=ParseMode.HTML)
    await create_challenge(chat_id, user_id, token, expires_at, msg.message_id)
    return msg.message_id


async def _send_math(
    bot: Bot, chat_id: int, user_id: int, user_name: str, expires_at: datetime
) -> int | None:
    a, b = random.randint(1, 20), random.randint(1, 20)
    answer = str(a + b)
    # Generate 3 wrong options
    wrong = set()
    while len(wrong) < 3:
        w = a + b + random.choice([-3, -2, -1, 1, 2, 3])
        if w > 0 and str(w) != answer:
            wrong.add(str(w))
    options = list(wrong) + [answer]
    random.shuffle(options)

    buttons = [
        InlineKeyboardButton(opt, callback_data=f"{CAP}:math:{user_id}:{opt}")
        for opt in options
    ]
    keyboard = InlineKeyboardMarkup([buttons[:2], buttons[2:]])
    text = (
        f"👋 Welcome, {mention_html(user_id, user_name)}!\n"
        f"Solve this to verify: <b>{a} + {b} = ?</b>"
    )
    msg = await bot.send_message(chat_id, text, reply_markup=keyboard, parse_mode=ParseMode.HTML)
    await create_challenge(chat_id, user_id, answer, expires_at, msg.message_id)
    return msg.message_id


async def verify_answer(
    bot: Bot, chat_id: int, user_id: int, provided: str
) -> bool:
    challenge = await get_challenge(chat_id, user_id)
    if challenge is None:
        return False
    if challenge["answer"] != provided:
        return False
    await delete_challenge(chat_id, user_id)
    if challenge.get("message_id"):
        try:
            await bot.delete_message(chat_id, challenge["message_id"])
        except Exception:
            pass
    return True


def _fmt_secs(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}s"
    return f"{seconds // 60}m {seconds % 60}s"
