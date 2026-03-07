"""Duplicate message detection using MD5 hashes per (chat, user)."""
from __future__ import annotations

import hashlib
from collections import defaultdict, deque

_MAX_HISTORY = 5
_history: dict[tuple[int, int], deque] = defaultdict(lambda: deque(maxlen=_MAX_HISTORY))


def _fingerprint(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()


def is_spam(chat_id: int, user_id: int, text: str) -> bool:
    """Returns True if the same message was recently sent by this user."""
    if not text:
        return False
    key = (chat_id, user_id)
    fp = _fingerprint(text)
    dq = _history[key]
    if fp in dq:
        return True
    dq.append(fp)
    return False
