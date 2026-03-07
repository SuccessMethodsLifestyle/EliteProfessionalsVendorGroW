"""
Master CallbackQueryHandler — routes all inline button presses.

Callback data format: PREFIX:action[:param1:param2…]
Prefixes: NAV, MOD, SET, FLT, CAP, ADM, FED, CFM
"""
from __future__ import annotations

import json
import structlog
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from config.constants import (
    ADM, CAP, CFM, FED, FLT, MOD, NAV, SET,
    MediaFlag, CAPTCHA_BUTTON, CAPTCHA_MATH,
)
from database.models.fed_ban import (
    create_federation, get_chat_federation, get_federation,
    get_fed_chats, join_federation, leave_federation, list_fed_bans,
)
from database.models.filter_word import add_word, list_words, remove_word
from database.models.group import get_group, set_field, toggle_field
from database.models.note import list_notes
from database.models.warn import clear_warns, get_warns
from keyboards.admin_tools_kb import admin_tools_menu, federation_menu
from keyboards.captcha_kb import timeout_keyboard, verification_menu
from keyboards.filters_kb import (
    blacklist_menu, filters_menu, flood_menu, link_menu, media_filters_keyboard,
)
from keyboards.group_menu import (
    goodbye_menu, group_settings_menu, notes_menu, rules_menu, welcome_menu,
)
from keyboards.main_menu import main_menu_keyboard
from keyboards.moderation_kb import duration_keyboard, moderation_menu, slow_mode_keyboard
from keyboards.pagination import paginated_keyboard
from keyboards.settings_kb import (
    language_keyboard, settings_menu, warn_action_keyboard, warn_limit_keyboard,
)
from services.ban_service import unban_user
from services.captcha_service import verify_answer
from services.export_service import export_members
from services.federation_service import fed_ban, fed_unban
from services.mute_service import unmute_user
from services.stats_service import format_stats
from utils.permissions import is_chat_admin

logger = structlog.get_logger()

# ─── Destination → callback data prefix for "back" navigation ────────────────
_BACK_MAP = {
    "main":           lambda: ("🏠 Admin Panel\nSelect a category:", main_menu_keyboard()),
    "moderation":     lambda: ("🔨 Moderation", moderation_menu()),
    "filters":        None,  # needs group data; handled dynamically
    "verification":   None,
    "group_settings": None,
    "settings":       None,
    "admin_tools":    lambda: ("🛡️ Admin Tools", admin_tools_menu()),
}


async def route(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    user = update.effective_user
    chat = update.effective_chat
    data = query.data or ""

    if not await is_chat_admin(context.bot, chat.id, user.id):
        await query.answer("Admin only.", show_alert=True)
        return

    parts = data.split(":")
    prefix = parts[0] if parts else ""

    try:
        if prefix == NAV:
            await _handle_nav(query, context, parts)
        elif prefix == MOD:
            await _handle_mod(query, context, parts)
        elif prefix == SET:
            await _handle_set(query, context, parts)
        elif prefix == FLT:
            await _handle_flt(query, context, parts)
        elif prefix == CAP:
            await _handle_cap(query, context, parts)
        elif prefix == ADM:
            await _handle_adm(query, context, parts)
        elif prefix == FED:
            await _handle_fed(query, context, parts)
        elif prefix == CFM:
            await _handle_cfm(query, context, parts)
    except Exception as e:
        logger.error("Callback error", data=data, error=str(e), exc_info=e)
        await query.answer("An error occurred.", show_alert=True)


# ─── NAV ─────────────────────────────────────────────────────────────────────
async def _handle_nav(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    chat_id = query.message.chat.id
    group = await get_group(chat_id)

    menus = {
        "main":           ("🏠 <b>Admin Panel</b>\nSelect a category:", main_menu_keyboard()),
        "moderation":     ("🔨 <b>Moderation</b>", moderation_menu()),
        "group_settings": ("⚙️ <b>Group Settings</b>", group_settings_menu(group)),
        "filters":        ("🚫 <b>Filters & Anti-Spam</b>", filters_menu(group)),
        "verification":   ("🔐 <b>Verification</b>", verification_menu(group)),
        "admin_tools":    ("🛡️ <b>Admin Tools</b>", admin_tools_menu()),
        "settings":       ("📋 <b>Settings</b>", settings_menu(group)),
    }

    if action == "back":
        target = parts[2] if len(parts) > 2 else "main"
        action = target

    if action in menus:
        text, kb = menus[action]
        await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=kb)


# ─── MOD ─────────────────────────────────────────────────────────────────────
async def _handle_mod(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    sub    = parts[2] if len(parts) > 2 else ""
    chat_id = query.message.chat.id

    if action == "slowmode":
        if sub == "start":
            await query.edit_message_text(
                "🐢 <b>Slow Mode</b>\nSelect delay:", parse_mode=ParseMode.HTML,
                reply_markup=slow_mode_keyboard(),
            )
        elif sub == "set":
            val = int(parts[3]) if len(parts) > 3 else 0
            await context.bot.set_chat_slow_mode_delay(chat_id, val)
            label = "Off" if val == 0 else f"{val}s"
            await query.edit_message_text(
                f"🐢 Slow mode set to <b>{label}</b>.", parse_mode=ParseMode.HTML,
                reply_markup=slow_mode_keyboard(),
            )
        return

    if sub == "start":
        prompts = {
            "ban":       "Reply to a user message with /ban to ban, or mention them.",
            "tempban":   "Use /ban @user 1d reason — or select duration:",
            "unban":     "Use /unban replying to a user message.",
            "kick":      "Use /kick replying to a user message.",
            "mute":      "Use /mute @user 1h reason — or select duration:",
            "unmute":    "Use /unmute replying to a user message.",
            "warn":      "Use /warn replying to a user message.",
            "unwarn":    "Use /unwarn replying to a user message.",
            "clearwarns":"Use /unwarn replying to a user, or this clears all.",
            "delete":    "Reply to any message with /del.",
            "restrict":  "Use /mute replying to target user.",
        }
        if action in ("tempban", "mute"):
            await query.edit_message_text(
                f"Select duration for {action}:",
                reply_markup=duration_keyboard(action),
            )
        else:
            await query.answer(prompts.get(action, "Use the corresponding slash command."), show_alert=True)
        return

    if sub == "dur":
        duration_str = parts[3] if len(parts) > 3 else "permanent"
        context.user_data[f"pending_{action}_duration"] = duration_str
        await query.answer(
            f"Duration set to {duration_str}. Now reply to the target user with /{action}.",
            show_alert=True,
        )


# ─── SET ─────────────────────────────────────────────────────────────────────
async def _handle_set(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    sub    = parts[2] if len(parts) > 2 else ""
    val    = parts[3] if len(parts) > 3 else ""
    chat_id = query.message.chat.id
    group = await get_group(chat_id)

    if action == "welcome":
        if sub == "menu":
            await query.edit_message_text("👋 <b>Welcome Settings</b>", parse_mode=ParseMode.HTML, reply_markup=welcome_menu(group))
        elif sub == "toggle":
            enabled = await toggle_field(chat_id, "welcome_enabled")
            group = await get_group(chat_id)
            await query.edit_message_text("👋 <b>Welcome Settings</b>", parse_mode=ParseMode.HTML, reply_markup=welcome_menu(group))
        elif sub == "preview":
            text = group.get("welcome_text") or "No welcome text set."
            await query.answer(text[:200], show_alert=True)
        elif sub == "edit":
            context.user_data["awaiting"] = "welcome_text"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the new welcome text now. Use {name}, {mention}, {chat}.", show_alert=True)

    elif action == "goodbye":
        if sub == "menu":
            await query.edit_message_text("👋 <b>Goodbye Settings</b>", parse_mode=ParseMode.HTML, reply_markup=goodbye_menu(group))
        elif sub == "toggle":
            await toggle_field(chat_id, "goodbye_enabled")
            group = await get_group(chat_id)
            await query.edit_message_text("👋 <b>Goodbye Settings</b>", parse_mode=ParseMode.HTML, reply_markup=goodbye_menu(group))
        elif sub == "edit":
            context.user_data["awaiting"] = "goodbye_text"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the new goodbye text now.", show_alert=True)

    elif action == "rules":
        if sub == "menu":
            await query.edit_message_text("📜 <b>Rules</b>", parse_mode=ParseMode.HTML, reply_markup=rules_menu())
        elif sub == "view":
            text = group.get("rules_text") or "No rules set."
            await query.answer(text[:200], show_alert=True)
        elif sub == "edit":
            context.user_data["awaiting"] = "rules_text"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the new rules text now.", show_alert=True)
        elif sub == "clear":
            await set_field(chat_id, "rules_text", "")
            await query.answer("Rules cleared.", show_alert=True)

    elif action == "notes":
        if sub == "menu":
            await query.edit_message_text("📝 <b>Notes</b>", parse_mode=ParseMode.HTML, reply_markup=notes_menu())
        elif sub == "list":
            notes = await list_notes(chat_id)
            text = "\n".join(f"• #{n}" for n in notes) if notes else "No notes."
            await query.answer(text[:200], show_alert=True)
        elif sub == "add":
            context.user_data["awaiting"] = "note_key"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send: key content (first word = key, rest = content)", show_alert=True)
        elif sub == "delete":
            context.user_data["awaiting"] = "note_delete"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the note key to delete.", show_alert=True)

    elif action == "pin":
        await query.answer("Reply to a message and use /pin.", show_alert=True)
    elif action == "unpin":
        await query.answer("Use /unpin to unpin the last message.", show_alert=True)

    elif action == "broadcast":
        context.user_data["awaiting"] = "broadcast"
        context.user_data["awaiting_chat"] = chat_id
        await query.answer("Send the message to broadcast to all groups.", show_alert=True)

    elif action == "auto_delete_service":
        await toggle_field(chat_id, "auto_delete_service")
        group = await get_group(chat_id)
        await query.edit_message_text("📋 <b>Settings</b>", parse_mode=ParseMode.HTML, reply_markup=settings_menu(group))

    elif action == "log_channel":
        context.user_data["awaiting"] = "log_channel"
        context.user_data["awaiting_chat"] = chat_id
        await query.answer("Forward a message from the log channel, or send its ID.", show_alert=True)

    elif action == "warn_limit":
        if sub == "set":
            await set_field(chat_id, "max_warns", int(val))
            group = await get_group(chat_id)
            await query.edit_message_text("Warn limit:", reply_markup=warn_limit_keyboard(group.get("max_warns", 3)))
        else:
            await query.edit_message_text("Set warn limit:", reply_markup=warn_limit_keyboard(group.get("max_warns", 3)))

    elif action == "warn_action":
        if sub == "set":
            await set_field(chat_id, "warn_action", val)
            group = await get_group(chat_id)
            await query.edit_message_text("Warn action:", reply_markup=warn_action_keyboard(group.get("warn_action", "ban")))
        else:
            await query.edit_message_text("Warn action:", reply_markup=warn_action_keyboard(group.get("warn_action", "ban")))

    elif action == "language":
        if sub == "set":
            await set_field(chat_id, "language", val)
            group = await get_group(chat_id)
            await query.edit_message_text("Language:", reply_markup=language_keyboard(group.get("language", "en")))
        else:
            await query.edit_message_text("Select language:", reply_markup=language_keyboard(group.get("language", "en")))

    elif action == "reset_confirm":
        from keyboards.shared import confirm_keyboard
        await query.edit_message_text(
            "⚠️ Reset ALL settings to defaults?",
            reply_markup=confirm_keyboard("reset_settings"),
        )


# ─── FLT ─────────────────────────────────────────────────────────────────────
async def _handle_flt(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    sub    = parts[2] if len(parts) > 2 else ""
    val    = parts[3] if len(parts) > 3 else ""
    chat_id = query.message.chat.id
    group = await get_group(chat_id)

    if action == "blacklist":
        if sub == "menu":
            await query.edit_message_text("📋 <b>Blacklist</b>", parse_mode=ParseMode.HTML, reply_markup=blacklist_menu(group))
        elif sub == "toggle":
            await toggle_field(chat_id, "blacklist_enabled")
            group = await get_group(chat_id)
            await query.edit_message_text("📋 <b>Blacklist</b>", parse_mode=ParseMode.HTML, reply_markup=blacklist_menu(group))
        elif sub == "add":
            context.user_data["awaiting"] = "blacklist_add"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the word/phrase to blacklist.", show_alert=True)
        elif sub == "remove":
            context.user_data["awaiting"] = "blacklist_remove"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the word to remove from blacklist.", show_alert=True)
        elif sub == "list":
            words = await list_words(chat_id)
            text = "\n".join(f"• {w}" for w in words) if words else "Blacklist is empty."
            await query.answer(text[:200], show_alert=True)

    elif action == "link":
        if sub == "menu":
            await query.edit_message_text("🔗 <b>Link Filter</b>", parse_mode=ParseMode.HTML, reply_markup=link_menu(group))
        elif sub == "toggle":
            await toggle_field(chat_id, "link_filter_enabled")
            group = await get_group(chat_id)
            await query.edit_message_text("🔗 <b>Link Filter</b>", parse_mode=ParseMode.HTML, reply_markup=link_menu(group))
        elif sub == "whitelist":
            context.user_data["awaiting"] = "link_whitelist"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send domains to whitelist separated by commas (e.g. youtube.com,t.me).", show_alert=True)

    elif action == "flood":
        if sub == "menu":
            await query.edit_message_text("💦 <b>Anti-Flood</b>", parse_mode=ParseMode.HTML, reply_markup=flood_menu(group))
        elif sub == "toggle":
            await toggle_field(chat_id, "antiflood_enabled")
            group = await get_group(chat_id)
            await query.edit_message_text("💦 <b>Anti-Flood</b>", parse_mode=ParseMode.HTML, reply_markup=flood_menu(group))
        elif sub == "rate":
            context.user_data["awaiting"] = "flood_rate"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the max messages per window (e.g. 5).", show_alert=True)
        elif sub == "window":
            context.user_data["awaiting"] = "flood_window"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the window in seconds (e.g. 10).", show_alert=True)

    elif action == "spam":
        if sub == "toggle":
            await toggle_field(chat_id, "antispam_enabled")
            group = await get_group(chat_id)
            await query.edit_message_text("🚫 <b>Filters</b>", parse_mode=ParseMode.HTML, reply_markup=filters_menu(group))

    elif action == "media":
        if sub == "menu":
            await query.edit_message_text("🖼️ <b>Media Filters</b>", parse_mode=ParseMode.HTML,
                reply_markup=media_filters_keyboard(group.get("media_filter_flags", 0)))
        elif sub == "toggle":
            flag_val = int(val)
            current = group.get("media_filter_flags", 0)
            new_flags = current ^ flag_val
            await set_field(chat_id, "media_filter_flags", new_flags)
            await query.edit_message_text("🖼️ <b>Media Filters</b>", parse_mode=ParseMode.HTML,
                reply_markup=media_filters_keyboard(new_flags))

    elif action == "forward":
        if sub == "toggle":
            await toggle_field(chat_id, "forward_filter")
            group = await get_group(chat_id)
            await query.edit_message_text("🚫 <b>Filters</b>", parse_mode=ParseMode.HTML, reply_markup=filters_menu(group))

    elif action == "username":
        if sub == "toggle":
            await toggle_field(chat_id, "username_filter")
            group = await get_group(chat_id)
            await query.edit_message_text("🚫 <b>Filters</b>", parse_mode=ParseMode.HTML, reply_markup=filters_menu(group))


# ─── CAP ─────────────────────────────────────────────────────────────────────
async def _handle_cap(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    sub    = parts[2] if len(parts) > 2 else ""
    val    = parts[3] if len(parts) > 3 else ""
    chat_id = query.message.chat.id
    user = query.from_user

    # Captcha answer buttons (sent to new members — user_id embedded in data)
    if action == "verify":
        target_id = int(sub) if sub else 0
        token = val
        if user.id != target_id:
            await query.answer("This captcha is not for you.", show_alert=True)
            return
        passed = await verify_answer(context.bot, chat_id, target_id, token)
        if passed:
            await query.answer("✅ Verified! Welcome.", show_alert=True)
        else:
            await query.answer("❌ Invalid. Try again.", show_alert=True)
        return

    if action == "math":
        target_id = int(sub) if sub else 0
        if user.id != target_id:
            await query.answer("This captcha is not for you.", show_alert=True)
            return
        passed = await verify_answer(context.bot, chat_id, target_id, val)
        if passed:
            await query.answer("✅ Correct! Welcome.", show_alert=True)
        else:
            await query.answer("❌ Wrong answer. Try again.", show_alert=True)
        return

    # Admin management of captcha settings
    from utils.permissions import is_chat_admin as _ica
    if not await _ica(context.bot, chat_id, user.id):
        return

    group = await get_group(chat_id)

    if action == "toggle":
        await toggle_field(chat_id, "captcha_enabled")
        group = await get_group(chat_id)
        await query.edit_message_text("🔐 <b>Verification</b>", parse_mode=ParseMode.HTML, reply_markup=verification_menu(group))

    elif action == "type":
        await set_field(chat_id, "captcha_type", sub)
        group = await get_group(chat_id)
        await query.edit_message_text("🔐 <b>Verification</b>", parse_mode=ParseMode.HTML, reply_markup=verification_menu(group))

    elif action == "timeout":
        if sub == "menu":
            await query.edit_message_text("⏱ <b>Captcha Timeout</b>", parse_mode=ParseMode.HTML,
                reply_markup=timeout_keyboard(group.get("captcha_timeout", 60)))
        elif sub == "set":
            await set_field(chat_id, "captcha_timeout", int(val))
            group = await get_group(chat_id)
            await query.edit_message_text("🔐 <b>Verification</b>", parse_mode=ParseMode.HTML, reply_markup=verification_menu(group))
        elif sub == "custom":
            context.user_data["awaiting"] = "captcha_timeout"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send custom timeout in seconds.", show_alert=True)


# ─── ADM ─────────────────────────────────────────────────────────────────────
async def _handle_adm(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    sub    = parts[2] if len(parts) > 2 else ""
    chat_id = query.message.chat.id

    if action == "admins":
        admins = await context.bot.get_chat_administrators(chat_id)
        from utils.formatters import mention_html
        lines = [f"• {mention_html(a.user.id, a.user.full_name)} — {a.status}" for a in admins]
        text = "<b>👥 Admins</b>\n" + "\n".join(lines)
        await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=admin_tools_menu())

    elif action == "promote":
        await query.answer("Reply to a user and use /promote [custom title].", show_alert=True)

    elif action == "demote":
        await query.answer("Reply to a user and use /demote.", show_alert=True)

    elif action == "stats":
        text = await format_stats(context.bot, chat_id)
        await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=admin_tools_menu())

    elif action == "export":
        await query.answer("Generating export…")
        doc = await export_members(context.bot, chat_id)
        await query.message.reply_document(doc, caption="Member export")


# ─── FED ─────────────────────────────────────────────────────────────────────
async def _handle_fed(query, context, parts):
    action = parts[1] if len(parts) > 1 else ""
    sub    = parts[2] if len(parts) > 2 else ""
    chat_id = query.message.chat.id
    user = query.from_user

    if action == "menu":
        await query.edit_message_text("🌐 <b>Federation</b>", parse_mode=ParseMode.HTML, reply_markup=federation_menu())

    elif action == "create":
        context.user_data["awaiting"] = "fed_create"
        context.user_data["awaiting_chat"] = chat_id
        await query.answer("Send the name for your new federation.", show_alert=True)

    elif action == "join":
        context.user_data["awaiting"] = "fed_join"
        context.user_data["awaiting_chat"] = chat_id
        await query.answer("Send the Federation ID to join.", show_alert=True)

    elif action == "leave":
        fed_id = await get_chat_federation(chat_id)
        if fed_id:
            await leave_federation(fed_id, chat_id)
            await query.answer("Left the federation.", show_alert=True)
        else:
            await query.answer("This chat is not in any federation.", show_alert=True)

    elif action == "info":
        fed_id = await get_chat_federation(chat_id)
        if fed_id:
            fed = await get_federation(fed_id)
            chats = await get_fed_chats(fed_id)
            await query.answer(
                f"Fed: {fed['name']}\nID: {fed_id}\nChats: {len(chats)}",
                show_alert=True,
            )
        else:
            await query.answer("Not in a federation.", show_alert=True)

    elif action == "ban":
        if sub == "start":
            context.user_data["awaiting"] = "fed_ban"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Reply to a user message and use /fban, or send user ID:reason.", show_alert=True)

    elif action == "unban":
        if sub == "start":
            context.user_data["awaiting"] = "fed_unban"
            context.user_data["awaiting_chat"] = chat_id
            await query.answer("Send the user ID to unban from the federation.", show_alert=True)

    elif action == "list":
        fed_id = await get_chat_federation(chat_id)
        if not fed_id:
            await query.answer("Not in a federation.", show_alert=True)
            return
        bans = await list_fed_bans(fed_id)
        text = "\n".join(f"• {b['user_id']} — {b['reason'] or 'no reason'}" for b in bans[:20])
        await query.answer(text[:200] or "No bans.", show_alert=True)


# ─── CFM ─────────────────────────────────────────────────────────────────────
async def _handle_cfm(query, context, parts):
    decision = parts[1] if len(parts) > 1 else ""
    action   = parts[2] if len(parts) > 2 else ""
    chat_id = query.message.chat.id

    if decision == "no":
        await query.edit_message_text(
            "❌ Cancelled.", reply_markup=main_menu_keyboard()
        )
        return

    if action == "reset_settings":
        from database.connection import get_db
        async with get_db() as db:
            await db.execute(
                "DELETE FROM groups WHERE chat_id=?", (chat_id,)
            )
            await db.execute(
                "INSERT INTO groups (chat_id) VALUES (?)", (chat_id,)
            )
            await db.commit()
        await query.edit_message_text(
            "✅ All settings reset to defaults.", reply_markup=main_menu_keyboard()
        )


# ─── Awaiting-text handler ────────────────────────────────────────────────────
async def handle_awaiting_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handles plain-text replies from admins when the bot is waiting for input
    (set welcome text, add blacklist word, etc.).
    """
    msg = update.effective_message
    user = update.effective_user
    chat = update.effective_chat
    awaiting = context.user_data.get("awaiting")
    target_chat = context.user_data.get("awaiting_chat")

    if not awaiting or not msg or not user:
        return
    if target_chat and chat and chat.id != target_chat:
        return

    text = msg.text or ""
    chat_id = chat.id

    handled = True
    if awaiting == "welcome_text":
        await set_field(chat_id, "welcome_text", text)
        await msg.reply_text("✅ Welcome text updated.")
    elif awaiting == "goodbye_text":
        await set_field(chat_id, "goodbye_text", text)
        await msg.reply_text("✅ Goodbye text updated.")
    elif awaiting == "rules_text":
        await set_field(chat_id, "rules_text", text)
        await msg.reply_text("✅ Rules updated.")
    elif awaiting == "note_key":
        parts = text.split(None, 1)
        if len(parts) < 2:
            await msg.reply_text("Format: key content")
            return
        from database.models.note import save_note
        await save_note(chat_id, parts[0], parts[1], user.id)
        await msg.reply_text(f"✅ Note '#{parts[0]}' saved.")
    elif awaiting == "note_delete":
        from database.models.note import delete_note
        deleted = await delete_note(chat_id, text.strip())
        await msg.reply_text(f"{'✅ Deleted' if deleted else '❌ Not found'}: #{text.strip()}")
    elif awaiting == "blacklist_add":
        from database.models.filter_word import add_word
        await add_word(chat_id, text.strip())
        await msg.reply_text(f"✅ Added to blacklist: {text.strip()}")
    elif awaiting == "blacklist_remove":
        from database.models.filter_word import remove_word
        removed = await remove_word(chat_id, text.strip())
        await msg.reply_text(f"{'✅ Removed' if removed else '❌ Not found'}: {text.strip()}")
    elif awaiting == "link_whitelist":
        domains = [d.strip() for d in text.split(",") if d.strip()]
        await set_field(chat_id, "link_whitelist", json.dumps(domains))
        await msg.reply_text(f"✅ Whitelist updated: {', '.join(domains)}")
    elif awaiting == "flood_rate":
        try:
            await set_field(chat_id, "flood_rate", int(text.strip()))
            await msg.reply_text(f"✅ Flood rate set to {text.strip()} messages.")
        except ValueError:
            await msg.reply_text("Please send a number.")
            return
    elif awaiting == "flood_window":
        try:
            await set_field(chat_id, "flood_window", int(text.strip()))
            await msg.reply_text(f"✅ Flood window set to {text.strip()}s.")
        except ValueError:
            await msg.reply_text("Please send a number.")
            return
    elif awaiting == "log_channel":
        try:
            ch_id = int(text.strip())
            await set_field(chat_id, "log_channel_id", ch_id)
            await msg.reply_text(f"✅ Log channel set to {ch_id}.")
        except ValueError:
            await msg.reply_text("Please send a valid channel ID (e.g. -100123456789).")
            return
    elif awaiting == "captcha_timeout":
        try:
            await set_field(chat_id, "captcha_timeout", int(text.strip()))
            await msg.reply_text(f"✅ Captcha timeout set to {text.strip()}s.")
        except ValueError:
            await msg.reply_text("Please send a number.")
            return
    elif awaiting == "broadcast":
        from services.broadcast_service import broadcast
        ok, fail = await broadcast(context.bot, msg)
        await msg.reply_text(f"📣 Broadcast done: {ok} sent, {fail} failed.")
    elif awaiting == "fed_create":
        from database.models.fed_ban import create_federation
        fed_id = await create_federation(text.strip(), user.id)
        await join_federation(fed_id, chat_id)
        await msg.reply_text(f"✅ Federation '{text.strip()}' created.\nID: <code>{fed_id}</code>", parse_mode=ParseMode.HTML)
    elif awaiting == "fed_join":
        fed_id = text.strip()
        fed = await get_federation(fed_id)
        if fed:
            await join_federation(fed_id, chat_id)
            await msg.reply_text(f"✅ Joined federation: {fed['name']}")
        else:
            await msg.reply_text("❌ Federation not found.")
    else:
        handled = False

    if handled:
        context.user_data.pop("awaiting", None)
        context.user_data.pop("awaiting_chat", None)
