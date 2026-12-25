"""Application configuration read from environment variables."""

import os
from typing import List


def _required(name: str) -> str:
    """Returns a required environment variable or fails with a clear message."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Environment variable {name} is not set (see .env.example)")
    return value


def _int(name: str, default: int) -> int:
    """Returns an integer environment variable, or the default if it is not set."""
    return int(os.environ.get(name, default))


def _list(name: str, default: str) -> List[str]:
    """Returns a comma separated environment variable as a list."""
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


class Config:
    """All settings come from the environment (.env), never from code."""

    SECRET_KEY = _required("SECRET_KEY")
    JWT_SECRET_KEY = _required("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = _int("JWT_ACCESS_TOKEN_MINUTES", 60) * 60

    SQLALCHEMY_DATABASE_URI = _required("DATABASE_URL")
    # Checks the connection before use, so the Engine survives a database restart.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "connect_args": {"connect_timeout": 3},
    }

    REDIS_URL = _required("REDIS_URL")

    # Allowed client addresses (CORS), comma separated.
    CORS_ORIGINS = _list("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")

    # WebSocket: the server pings every browser, so a dead connection is noticed and removed.
    SOCK_SERVER_OPTIONS = {"ping_interval": _int("WS_PING_SECONDS", 25)}

    # Images are stored on the server (Docker volume), the database keeps only the path.
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "uploads")
    MAX_CONTENT_LENGTH = _int("MAX_UPLOAD_MB", 5) * 1024 * 1024

    # Email over SMTP (Gmail with an app password, STARTTLS on port 587).
    # MAIL_BACKEND: "smtp" really sends, "console" only logs the message (development).
    MAIL_BACKEND = os.environ.get("MAIL_BACKEND", "smtp")
    MAIL_HOST = os.environ.get("MAIL_HOST", "smtp.gmail.com")
    MAIL_PORT = _int("MAIL_PORT", 587)
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    # The sender is the Gmail account itself, unless another address is set.
    MAIL_FROM = os.environ.get("MAIL_FROM") or MAIL_USERNAME
    MAIL_TIMEOUT_SECONDS = _int("MAIL_TIMEOUT_SECONDS", 10)
    # A failed email is tried again after a pause, then it goes to the list of failed emails.
    MAIL_MAX_ATTEMPTS = _int("MAIL_MAX_ATTEMPTS", 3)
    MAIL_RETRY_SECONDS = _int("MAIL_RETRY_SECONDS", 10)

    # Login blocking: 3 failed attempts block the account for 15 minutes.
    LOGIN_MAX_ATTEMPTS = _int("LOGIN_MAX_ATTEMPTS", 3)
    LOGIN_BLOCK_SECONDS = _int("LOGIN_BLOCK_SECONDS", 15 * 60)

    # Weather (Open-Meteo, no API key).
    WEATHER_API_URL = os.environ.get("WEATHER_API_URL", "https://api.open-meteo.com/v1/forecast")
    WEATHER_API_TIMEOUT_SECONDS = _int("WEATHER_API_TIMEOUT_SECONDS", 5)
    WEATHER_CACHE_TTL_SECONDS = _int("WEATHER_CACHE_TTL_SECONDS", 30 * 60)
    WEATHER_BACKUP_TTL_SECONDS = _int("WEATHER_BACKUP_TTL_SECONDS", 6 * 60 * 60)

    # Cached top authors; also deleted at once when a trail or a rating changes.
    TOP_AUTHORS_CACHE_SECONDS = _int("TOP_AUTHORS_CACHE_SECONDS", 10 * 60)

    # Cached most popular trails; also deleted at once when a trail, a rating or a favorite changes.
    POPULAR_TRAILS_CACHE_SECONDS = _int("POPULAR_TRAILS_CACHE_SECONDS", 10 * 60)
    POPULAR_TRAILS_LIMIT = _int("POPULAR_TRAILS_LIMIT", 10)

    # How long a request waits for the process that builds the PDF report.
    REPORT_TIMEOUT_SECONDS = _int("REPORT_TIMEOUT_SECONDS", 30)

    # Circuit breaker for the weather API.
    BREAKER_FAILURE_THRESHOLD = _int("BREAKER_FAILURE_THRESHOLD", 5)
    BREAKER_OPEN_SECONDS = _int("BREAKER_OPEN_SECONDS", 60)

    # Storm warning worker.
    STORM_CHECK_INTERVAL_SECONDS = _int("STORM_CHECK_INTERVAL_SECONDS", 30 * 60)
    STORM_FORECAST_HOURS = _int("STORM_FORECAST_HOURS", 24)
    STORM_WIND_THRESHOLD_KMH = _int("STORM_WIND_THRESHOLD_KMH", 60)
    STORM_PRECIPITATION_THRESHOLD_MM = _int("STORM_PRECIPITATION_THRESHOLD_MM", 20)
