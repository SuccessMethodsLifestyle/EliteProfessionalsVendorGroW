"""Async SQLite connection management using aiosqlite."""
from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import aiosqlite

from config.settings import config

_db: aiosqlite.Connection | None = None
_lock = asyncio.Lock()


async def get_connection() -> aiosqlite.Connection:
    """Return the shared database connection, initialising it on first call."""
    global _db
    if _db is None:
        async with _lock:
            if _db is None:
                os.makedirs(os.path.dirname(config.DATABASE_PATH) or ".", exist_ok=True)
                _db = await aiosqlite.connect(config.DATABASE_PATH)
                _db.row_factory = aiosqlite.Row
                await _db.execute("PRAGMA journal_mode=WAL")
                await _db.execute("PRAGMA foreign_keys=ON")
    return _db


@asynccontextmanager
async def get_db() -> AsyncGenerator[aiosqlite.Connection, None]:
    """Context manager that yields the shared connection."""
    conn = await get_connection()
    yield conn


async def close_connection() -> None:
    """Close the database connection gracefully."""
    global _db
    if _db is not None:
        await _db.close()
        _db = None
