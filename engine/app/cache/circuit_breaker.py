"""Circuit breaker for the weather API, with its state in Redis.

The state is in Redis (not in memory), so it is the same for every Engine
process and for the worker. States:

    closed     calls go through, failures in a row are counted
    open       calls are stopped for a short time (key with a TTL)
    half_open  the pause is over, one probe call decides: close or open again
"""

import logging
from typing import Any, Callable, Dict, Tuple

import redis
from redis.exceptions import RedisError

from app.cache import keys

logger = logging.getLogger(__name__)

STATE_CLOSED = "closed"
STATE_OPEN = "open"
STATE_HALF_OPEN = "half_open"

# If the process with the probe call dies, another probe is allowed after this time.
# It must be longer than one API call with its timeout.
PROBE_TTL_SECONDS = 15


class CircuitOpenError(Exception):
    """The call was not made, because the breaker is open (or another probe is running)."""


class CircuitBreaker:
    """Stops calls to a service that keeps failing and checks later if it works again."""

    def __init__(self, redis_conn: redis.Redis, failure_threshold: int, open_seconds: int) -> None:
        """Receives Redis and the limits from the configuration."""
        self.redis_conn = redis_conn
        self.failure_threshold = failure_threshold
        self.open_seconds = open_seconds
        # The counter must outlive the open state: it tells that the breaker is half open.
        self.failures_ttl_seconds = open_seconds * 10

    def call(self, func: Callable[..., Any], *args: Any) -> Any:
        """Runs func(*args) if the breaker allows it, otherwise raises CircuitOpenError.

        An error of func counts as a failure and is raised again to the caller.
        """
        self._check_allowed()
        try:
            result = func(*args)
        except Exception:
            self._on_failure()
            raise
        self._on_success()
        return result

    def status(self) -> Dict[str, Any]:
        """Current state for the administrator."""
        is_open, failures = self._read()
        retry_after = max(self.redis_conn.ttl(keys.BREAKER_OPEN), 0) if is_open else 0
        return {
            "state": self._state(is_open, failures),
            "failures": failures,
            "failure_threshold": self.failure_threshold,
            "retry_after": retry_after,
        }

    def _read(self) -> Tuple[bool, int]:
        """Reads both keys at once: (is_open, failures)."""
        open_key, failures = self.redis_conn.mget(keys.BREAKER_OPEN, keys.BREAKER_FAILURES)
        return open_key is not None, int(failures or 0)

    def _state(self, is_open: bool, failures: int) -> str:
        """The state is not stored, it follows from the two keys."""
        if is_open:
            return STATE_OPEN
        if failures >= self.failure_threshold:
            return STATE_HALF_OPEN
        return STATE_CLOSED

    def _check_allowed(self) -> None:
        """Raises CircuitOpenError if the call must not be made now."""
        try:
            state = self._state(*self._read())
            if state == STATE_CLOSED:
                return
            # SET NX: only the first caller creates the key, so only one probe call goes out.
            if state == STATE_HALF_OPEN and self.redis_conn.set(
                keys.BREAKER_PROBE, 1, nx=True, ex=PROBE_TTL_SECONDS
            ):
                logger.info("Circuit breaker is half open, sending one probe call")
                return
        except RedisError as e:
            # Without Redis there is no state, so the call goes through (it still has a timeout).
            logger.warning("Circuit breaker state is not available: %s", e)
            return
        raise CircuitOpenError(f"Circuit breaker is {state}")

    def _on_success(self) -> None:
        """A good answer closes the breaker and resets the counter."""
        try:
            self.redis_conn.delete(keys.BREAKER_FAILURES, keys.BREAKER_PROBE)
        except RedisError as e:
            logger.warning("Circuit breaker was not updated: %s", e)

    def _on_failure(self) -> None:
        """Counts the failure; at the threshold (or after a failed probe) opens the breaker."""
        try:
            failures = self.redis_conn.incr(keys.BREAKER_FAILURES)
            self.redis_conn.expire(keys.BREAKER_FAILURES, self.failures_ttl_seconds)
            if failures >= self.failure_threshold:
                self.redis_conn.set(keys.BREAKER_OPEN, 1, ex=self.open_seconds)
                self.redis_conn.delete(keys.BREAKER_PROBE)
                logger.warning("Circuit breaker is open for %s s", self.open_seconds)
        except RedisError as e:
            logger.warning("Circuit breaker was not updated: %s", e)
