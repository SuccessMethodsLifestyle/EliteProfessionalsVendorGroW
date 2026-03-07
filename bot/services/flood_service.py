"""Sliding-window in-memory flood tracker."""
from __future__ import annotations

import time
from collections import defaultdict, deque


# Keyed by (chat_id, user_id) → deque of timestamps
_tracker: dict[tuple[int, int], deque] = defaultdict(deque)


def check_flood(
    chat_id: int,
    user_id: int,
    rate: int,
    window: int,
) -> bool:
    """
    Returns True if the user is flooding (exceeded `rate` messages in `window` seconds).
    Automatically purges old timestamps.
    """
    key = (chat_id, user_id)
    now = time.monotonic()
    dq = _tracker[key]

    # Remove timestamps outside the window
    while dq and dq[0] < now - window:
        dq.popleft()

    dq.append(now)
    return len(dq) > rate


def reset_user(chat_id: int, user_id: int) -> None:
    _tracker.pop((chat_id, user_id), None)
