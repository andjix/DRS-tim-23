"""All Redis keys in one place (nobody writes a key by hand in other files).

TTL and invalidation of each key are described in PLAN_RADA.md, chapter 2.8.
"""

# Pub/sub channel and queues (no TTL).
EVENTS_CHANNEL = "events"
EMAIL_QUEUE = "queue:email"
EMAIL_QUEUE_FAILED = "queue:email:failed"

# Cached lists (TTL from the configuration, deleted when data changes).
TOP_AUTHORS = "cache:authors:top"
POPULAR_TRAILS = "cache:trails:popular"

# Weather circuit breaker state (shared by all Engine processes and the worker).
BREAKER_FAILURES = "cb:weather:failures"
BREAKER_OPEN = "cb:weather:open"
BREAKER_PROBE = "cb:weather:probe"


def login_fail(email: str) -> str:
    """Counter of failed logins for one email (INCR, TTL = block time)."""
    return f"login:fail:{email}"


def login_lock(email: str) -> str:
    """Exists while login for this email is blocked (TTL = block time)."""
    return f"login:lock:{email}"


def jwt_blacklist(jti: str) -> str:
    """Logged out token (by its jti); lives until the token would expire."""
    return f"jwt:blacklist:{jti}"


def _coordinate(value: float) -> str:
    """Rounds a coordinate to 2 decimals, so trails with the same peak share one key."""
    return f"{float(value):.2f}"


def weather(lat: float, lon: float) -> str:
    """Cached forecast for the rounded coordinates (TTL 30 min)."""
    return f"weather:{_coordinate(lat)}:{_coordinate(lon)}"


def weather_backup(lat: float, lon: float) -> str:
    """Backup copy of the forecast, used when the API is not available (TTL 6 h)."""
    return f"weather:backup:{_coordinate(lat)}:{_coordinate(lon)}"


def storm_sent(trail_id: int, event: str, date: str) -> str:
    """Marks that a storm warning was already sent (SET NX, TTL 24 h)."""
    return f"storm:sent:{trail_id}:{event}:{date}"
