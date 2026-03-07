from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Required
    BOT_TOKEN: str
    OWNER_ID: int

    # Database
    DATABASE_PATH: str = "data/bot.db"

    # Moderation defaults
    MAX_WARNS: int = 3
    FLOOD_RATE: int = 5
    FLOOD_WINDOW: int = 10
    CAPTCHA_TIMEOUT: int = 60

    # Logging
    LOG_CHANNEL_ID: int | None = None
    LOG_LEVEL: str = "INFO"

    # Language
    DEFAULT_LANGUAGE: str = "en"

    # Webhook (empty = polling)
    WEBHOOK_URL: str = ""
    WEBHOOK_PORT: int = 8443
    WEBHOOK_SECRET: str = ""


config = Settings()  # type: ignore[call-arg]
