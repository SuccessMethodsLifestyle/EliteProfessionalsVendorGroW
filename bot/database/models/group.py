"""Group/chat settings repository."""
from __future__ import annotations

from database.connection import get_db

_DEFAULTS = {
    "welcome_enabled": 0, "welcome_text": "",
    "goodbye_enabled": 0, "goodbye_text": "",
    "rules_text": "",
    "antiflood_enabled": 0, "flood_rate": 5, "flood_window": 10,
    "link_filter_enabled": 0, "link_whitelist": "[]",
    "blacklist_enabled": 0, "captcha_enabled": 0,
    "captcha_type": "button", "captcha_timeout": 60,
    "media_filter_flags": 0, "forward_filter": 0, "username_filter": 0,
    "auto_delete_service": 0, "log_channel_id": None,
    "slow_mode_delay": 0, "language": "en",
    "max_warns": 3, "warn_action": "ban", "antispam_enabled": 0,
}


async def ensure_group(chat_id: int, title: str = "") -> None:
    async with get_db() as db:
        await db.execute(
            "INSERT OR IGNORE INTO groups (chat_id, title) VALUES (?, ?)",
            (chat_id, title),
        )
        await db.commit()


async def get_group(chat_id: int) -> dict:
    async with get_db() as db:
        row = await (
            await db.execute("SELECT * FROM groups WHERE chat_id = ?", (chat_id,))
        ).fetchone()
        if row:
            return dict(row)
        # Auto-create with defaults if missing
        await db.execute("INSERT OR IGNORE INTO groups (chat_id) VALUES (?)", (chat_id,))
        await db.commit()
        return {"chat_id": chat_id, **_DEFAULTS}


async def set_field(chat_id: int, field: str, value) -> None:
    """Update a single settings field for a chat."""
    # Allowlist to prevent SQL injection
    allowed = set(_DEFAULTS.keys()) | {"title"}
    if field not in allowed:
        raise ValueError(f"Unknown field: {field}")
    async with get_db() as db:
        await db.execute(
            f"UPDATE groups SET {field} = ?, updated_at = CURRENT_TIMESTAMP WHERE chat_id = ?",
            (value, chat_id),
        )
        await db.commit()


async def toggle_field(chat_id: int, field: str) -> bool:
    """Toggle a boolean field. Returns the new value."""
    group = await get_group(chat_id)
    new_val = 0 if group.get(field) else 1
    await set_field(chat_id, field, new_val)
    return bool(new_val)
