"""WebSocket connections of this Engine process and the thread that delivers events to them."""

import json
import logging
import threading
import time
from typing import Any, Dict, List, Optional

import redis
from redis.exceptions import RedisError
from simple_websocket import ConnectionClosed

from app.cache import keys

logger = logging.getLogger(__name__)

RECONNECT_SECONDS = 3


class ConnectionRegistry:
    """Remembers who is connected. Many threads use it, so every access takes the lock."""

    def __init__(self) -> None:
        """Creates an empty registry."""
        self._lock = threading.Lock()
        self._connections: List[Dict[str, Any]] = []

    def add(self, ws: Any, user_id: int, role: str) -> None:
        """Adds a connection; one user may have more (several tabs)."""
        with self._lock:
            self._connections.append({"ws": ws, "user_id": user_id, "role": role})

    def remove(self, ws: Any) -> None:
        """Removes a closed connection."""
        with self._lock:
            self._connections = [item for item in self._connections if item["ws"] is not ws]

    def send(self, message: Dict[str, Any], user_ids: List[int], role: Optional[str]) -> None:
        """Sends the message to the listed users and to everyone with the role."""
        with self._lock:
            receivers = [
                item["ws"]
                for item in self._connections
                if item["user_id"] in user_ids or (role is not None and item["role"] == role)
            ]
        # Sending is outside the lock, so a slow browser does not stop new connections.
        text = json.dumps(message)
        for ws in receivers:
            try:
                ws.send(text)
            except (ConnectionClosed, OSError):
                self.remove(ws)


class EventListener:
    """One background thread per Engine process: Redis channel -> connected browsers."""

    def __init__(self, registry: ConnectionRegistry) -> None:
        """Receives the registry with the connections."""
        self.registry = registry
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None

    def start(self, redis_conn: redis.Redis) -> None:
        """Starts the thread once; every next call does nothing."""
        with self._lock:
            if self._thread is None:
                self._thread = threading.Thread(
                    target=self._run, args=(redis_conn,), name="event_listener", daemon=True
                )
                self._thread.start()

    def _run(self, redis_conn: redis.Redis) -> None:
        """Listens forever; if Redis is not available, tries again after a pause."""
        while True:
            try:
                with redis_conn.pubsub(ignore_subscribe_messages=True) as pubsub:
                    pubsub.subscribe(keys.EVENTS_CHANNEL)
                    while True:
                        event = pubsub.get_message(timeout=1)
                        if event is not None:
                            self._deliver(event["data"])
            except RedisError as e:
                logger.error("Event listener lost Redis: %s", e)
                time.sleep(RECONNECT_SECONDS)

    def _deliver(self, raw_event: str) -> None:
        """Sends one event; a damaged event is only logged, so the thread keeps working."""
        try:
            event = json.loads(raw_event)
            self.registry.send(event["message"], event["user_ids"], event["role"])
        except (KeyError, TypeError, ValueError) as e:
            logger.error("Event was not delivered: %s", e)
        except Exception as e:
            logger.exception("Unexpected error while delivering an event: %s", e)


registry = ConnectionRegistry()
listener = EventListener(registry)
