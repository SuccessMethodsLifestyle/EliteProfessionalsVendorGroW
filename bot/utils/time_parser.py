"""Parse human-readable duration strings into timedeltas."""
from __future__ import annotations

import re
from datetime import timedelta

_PATTERN = re.compile(r"(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?")

UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def parse_duration(text: str) -> timedelta | None:
    """
    Parse strings like "1d", "2h30m", "90s", "permanent" into timedelta.
    Returns None for "permanent" / "0" / unparseable.
    """
    text = text.strip().lower()
    if text in ("permanent", "0", "forever", "inf"):
        return None

    total_seconds = 0
    for value, unit in re.findall(r"(\d+)([dhms])", text):
        total_seconds += int(value) * UNITS[unit]

    if total_seconds <= 0:
        return None
    return timedelta(seconds=total_seconds)


def format_duration(td: timedelta | None) -> str:
    """Format a timedelta back into a human-readable string."""
    if td is None:
        return "permanent"
    total = int(td.total_seconds())
    parts = []
    for unit, secs in [("d", 86400), ("h", 3600), ("m", 60), ("s", 1)]:
        if total >= secs:
            parts.append(f"{total // secs}{unit}")
            total %= secs
    return "".join(parts) or "0s"
