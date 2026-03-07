"""Message formatting helpers."""
from __future__ import annotations

from telegram import User


def mention_html(user_id: int, name: str) -> str:
    return f'<a href="tg://user?id={user_id}">{escape_html(name)}</a>'


def mention_user(user: User) -> str:
    return mention_html(user.id, user.full_name)


def escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def format_user(user: User) -> str:
    name = mention_user(user)
    if user.username:
        return f"{name} (@{user.username})"
    return f"{name} [<code>{user.id}</code>]"


def substitute_vars(template: str, user: User, chat_title: str = "") -> str:
    """Replace {name}, {mention}, {username}, {id}, {chat} in template strings."""
    return (
        template
        .replace("{name}", escape_html(user.full_name))
        .replace("{mention}", mention_user(user))
        .replace("{username}", f"@{user.username}" if user.username else escape_html(user.full_name))
        .replace("{id}", str(user.id))
        .replace("{chat}", escape_html(chat_title))
    )
