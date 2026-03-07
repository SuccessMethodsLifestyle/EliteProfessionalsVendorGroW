"""Central message processing pipeline — all filter checks in priority order."""
from __future__ import annotations

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from config.constants import MediaFlag
from database.models.filter_word import is_blacklisted
from database.models.group import ensure_group, get_group
from database.models.note import get_note
from database.models.stats import increment
from database.models.user import upsert_user
from services.ban_service import kick_user
from services.flood_service import check_flood
from services.mute_service import mute_user
from services.spam_service import is_spam

import json
import re

_URL_RE = re.compile(r"https?://[^\s]+|t\.me/[^\s]+", re.IGNORECASE)


async def process_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    chat = update.effective_chat

    if not msg or not user or not chat or user.is_bot:
        return
    if chat.type not in ("group", "supergroup"):
        return

    await upsert_user(user)
    await ensure_group(chat.id, chat.title or "")
    group = await get_group(chat.id)
    await increment(chat.id, "messages")

    # Skip admins for all filters
    from utils.permissions import is_chat_admin
    if await is_chat_admin(context.bot, chat.id, user.id):
        return

    text = msg.text or msg.caption or ""

    # 1. Username filter: user must have @username
    if group.get("username_filter") and not user.username:
        await msg.delete()
        return

    # 2. Forward filter
    if group.get("forward_filter") and msg.forward_date:
        await msg.delete()
        return

    # 3. Anti-flood
    if group.get("antiflood_enabled"):
        rate = group.get("flood_rate", 5)
        window = group.get("flood_window", 10)
        if check_flood(chat.id, user.id, rate, window):
            await msg.delete()
            await mute_user(
                context.bot, chat.id, user.id,
                "AutoMod", context.bot.id,
                user.full_name, "Flooding",
            )
            return

    # 4. Anti-spam (duplicate detection)
    if group.get("antispam_enabled") and text:
        if is_spam(chat.id, user.id, text):
            await msg.delete()
            return

    # 5. Link filter
    if group.get("link_filter_enabled") and text:
        urls = _URL_RE.findall(text)
        if urls:
            whitelist = json.loads(group.get("link_whitelist", "[]"))
            blocked = any(
                not any(w.lower() in url.lower() for w in whitelist)
                for url in urls
            )
            if blocked or not whitelist:
                await msg.delete()
                return

    # 6. Blacklist
    if group.get("blacklist_enabled") and text:
        matched = await is_blacklisted(chat.id, text)
        if matched:
            await msg.delete()
            return

    # 7. Media type filter
    flags = group.get("media_filter_flags", 0)
    if flags:
        await _check_media(msg, flags)
        return

    # 8. Note triggers: #keyword or /notename
    if text:
        key = None
        if text.startswith("#"):
            key = text[1:].split()[0].lower()
        elif text.startswith("/"):
            parts = text[1:].split()
            if parts:
                key = parts[0].lower()
        if key:
            note = await get_note(chat.id, key)
            if note:
                await msg.reply_html(note["content"])


async def _check_media(msg, flags: int) -> None:
    if msg.photo and (flags & MediaFlag.PHOTO):
        await msg.delete()
    elif msg.video and (flags & MediaFlag.VIDEO):
        await msg.delete()
    elif msg.audio and (flags & MediaFlag.AUDIO):
        await msg.delete()
    elif msg.sticker and (flags & MediaFlag.STICKER):
        await msg.delete()
    elif msg.animation and (flags & MediaFlag.GIF):
        await msg.delete()
    elif msg.document and (flags & MediaFlag.DOCUMENT):
        await msg.delete()
    elif msg.voice and (flags & MediaFlag.VOICE):
        await msg.delete()
    elif msg.poll and (flags & MediaFlag.POLL):
        await msg.delete()
