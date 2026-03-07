"""Callback data prefixes and shared enumerations used bot-wide."""
from __future__ import annotations

from enum import IntFlag


# ─── Callback data prefixes ──────────────────────────────────────────────────
# Format: PREFIX:action[:params…]
# Keep these short — Telegram limits callback_data to 64 bytes.

NAV = "NAV"   # navigation (back / main menu)
MOD = "MOD"   # moderation actions
SET = "SET"   # group settings
FLT = "FLT"   # filters & anti-spam
CAP = "CAP"   # captcha / verification
ADM = "ADM"   # admin tools
CFM = "CFM"   # confirm / cancel generic flow
FED = "FED"   # federation


# ─── Media filter bitmask ────────────────────────────────────────────────────
class MediaFlag(IntFlag):
    PHOTO    = 1 << 0
    VIDEO    = 1 << 1
    AUDIO    = 1 << 2
    STICKER  = 1 << 3
    GIF      = 1 << 4
    DOCUMENT = 1 << 5
    VOICE    = 1 << 6
    POLL     = 1 << 7


MEDIA_FLAG_LABELS: dict[MediaFlag, str] = {
    MediaFlag.PHOTO:    "Photo",
    MediaFlag.VIDEO:    "Video",
    MediaFlag.AUDIO:    "Audio",
    MediaFlag.STICKER:  "Sticker",
    MediaFlag.GIF:      "GIF",
    MediaFlag.DOCUMENT: "Document",
    MediaFlag.VOICE:    "Voice",
    MediaFlag.POLL:     "Poll",
}


# ─── Warn auto-action options ────────────────────────────────────────────────
WARN_ACTIONS = ("ban", "kick", "mute")

# ─── Slow-mode presets (seconds) ────────────────────────────────────────────
SLOW_MODE_OPTIONS = [0, 5, 10, 30, 60, 300]

# ─── Captcha types ───────────────────────────────────────────────────────────
CAPTCHA_BUTTON = "button"
CAPTCHA_MATH   = "math"

# ─── Conversation states ─────────────────────────────────────────────────────
(
    AWAIT_WELCOME_TEXT,
    AWAIT_GOODBYE_TEXT,
    AWAIT_RULES_TEXT,
    AWAIT_NOTE_KEY,
    AWAIT_NOTE_CONTENT,
    AWAIT_BLACKLIST_WORD,
    AWAIT_LOG_CHANNEL,
    AWAIT_BROADCAST_MSG,
    AWAIT_BROADCAST_CONFIRM,
    AWAIT_BAN_USER,
    AWAIT_BAN_DURATION,
    AWAIT_BAN_REASON,
    AWAIT_MUTE_USER,
    AWAIT_MUTE_DURATION,
    AWAIT_WARN_USER,
    AWAIT_WARN_REASON,
    AWAIT_UNBAN_USER,
    AWAIT_UNMUTE_USER,
    AWAIT_KICK_USER,
    AWAIT_UNWARN_USER,
    AWAIT_PROMOTE_USER,
    AWAIT_PROMOTE_TITLE,
    AWAIT_DEMOTE_USER,
    AWAIT_FED_NAME,
    AWAIT_FED_ID,
    AWAIT_FED_BAN_USER,
    AWAIT_FED_BAN_REASON,
    AWAIT_FED_UNBAN_USER,
    AWAIT_CAPTCHA_TIMEOUT,
    AWAIT_FLOOD_RATE,
    AWAIT_FLOOD_WINDOW,
    AWAIT_LINK_WHITELIST,
    AWAIT_SLOW_MODE_VALUE,
) = range(33)
