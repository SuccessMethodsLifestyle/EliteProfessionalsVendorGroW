"""Database schema creation and versioned migrations."""
from __future__ import annotations

import aiosqlite

from database.connection import get_db

SCHEMA_VERSION = 1

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS users (
    user_id    INTEGER PRIMARY KEY,
    username   TEXT,
    first_name TEXT,
    last_name  TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS groups (
    chat_id              INTEGER PRIMARY KEY,
    title                TEXT,
    welcome_enabled      INTEGER DEFAULT 0,
    welcome_text         TEXT    DEFAULT '',
    goodbye_enabled      INTEGER DEFAULT 0,
    goodbye_text         TEXT    DEFAULT '',
    rules_text           TEXT    DEFAULT '',
    antiflood_enabled    INTEGER DEFAULT 0,
    flood_rate           INTEGER DEFAULT 5,
    flood_window         INTEGER DEFAULT 10,
    link_filter_enabled  INTEGER DEFAULT 0,
    link_whitelist       TEXT    DEFAULT '[]',
    blacklist_enabled    INTEGER DEFAULT 0,
    captcha_enabled      INTEGER DEFAULT 0,
    captcha_type         TEXT    DEFAULT 'button',
    captcha_timeout      INTEGER DEFAULT 60,
    media_filter_flags   INTEGER DEFAULT 0,
    forward_filter       INTEGER DEFAULT 0,
    username_filter      INTEGER DEFAULT 0,
    auto_delete_service  INTEGER DEFAULT 0,
    log_channel_id       INTEGER DEFAULT NULL,
    slow_mode_delay      INTEGER DEFAULT 0,
    language             TEXT    DEFAULT 'en',
    max_warns            INTEGER DEFAULT 3,
    warn_action          TEXT    DEFAULT 'ban',
    antispam_enabled     INTEGER DEFAULT 0,
    updated_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS warns (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id    INTEGER NOT NULL,
    user_id    INTEGER NOT NULL,
    warned_by  INTEGER NOT NULL,
    reason     TEXT    DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id    INTEGER NOT NULL,
    key        TEXT    NOT NULL,
    content    TEXT    NOT NULL,
    created_by INTEGER NOT NULL,
    UNIQUE(chat_id, key)
);

CREATE TABLE IF NOT EXISTS filter_words (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    word    TEXT    NOT NULL,
    UNIQUE(chat_id, word)
);

CREATE TABLE IF NOT EXISTS federations (
    fed_id   TEXT PRIMARY KEY,
    name     TEXT    NOT NULL,
    owner_id INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS fed_chats (
    fed_id  TEXT    NOT NULL,
    chat_id INTEGER NOT NULL,
    PRIMARY KEY (fed_id, chat_id)
);

CREATE TABLE IF NOT EXISTS fed_bans (
    fed_id     TEXT    NOT NULL,
    user_id    INTEGER NOT NULL,
    reason     TEXT    DEFAULT '',
    banned_by  INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (fed_id, user_id)
);

CREATE TABLE IF NOT EXISTS captcha_challenges (
    chat_id    INTEGER NOT NULL,
    user_id    INTEGER NOT NULL,
    answer     TEXT    NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    message_id INTEGER,
    PRIMARY KEY (chat_id, user_id)
);

CREATE TABLE IF NOT EXISTS stats (
    chat_id  INTEGER NOT NULL,
    date     DATE    NOT NULL,
    messages INTEGER DEFAULT 0,
    joins    INTEGER DEFAULT 0,
    leaves   INTEGER DEFAULT 0,
    bans     INTEGER DEFAULT 0,
    PRIMARY KEY (chat_id, date)
);
"""


async def run_migrations() -> None:
    """Create all tables if they don't exist and update schema version."""
    async with get_db() as db:
        await db.executescript(SCHEMA_SQL)
        row = await (await db.execute("SELECT version FROM schema_version")).fetchone()
        if row is None:
            await db.execute("INSERT INTO schema_version VALUES (?)", (SCHEMA_VERSION,))
        await db.commit()
