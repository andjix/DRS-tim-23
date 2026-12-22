"""Publishing real-time events. Services call these functions, never the connections directly.

An event goes to a Redis channel (pub/sub), because the worker container and
other Engine instances do not share memory with the Engine that keeps the
WebSocket connections. Every Engine listens to the channel (connections.py).
"""

import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from redis.exceptions import RedisError

from app.cache import keys
from app.extensions import redis_client

logger = logging.getLogger(__name__)


def publish_to_users(user_ids: List[int], event_type: str, data: Dict[str, Any]) -> None:
    """Sends an event to the listed users (only those who are connected get it)."""
    _publish(event_type, data, user_ids=user_ids)


def publish_to_role(role: str, event_type: str, data: Dict[str, Any]) -> None:
    """Sends an event to every connected user with the role, e.g. "admin"."""
    _publish(event_type, data, role=role)


def _publish(
    event_type: str,
    data: Dict[str, Any],
    user_ids: Optional[List[int]] = None,
    role: Optional[str] = None,
) -> None:
    """Puts the event on the channel, together with who should receive it."""
    event = {
        "user_ids": user_ids or [],
        "role": role,
        # Only this part is sent to the browser.
        "message": {
            "type": event_type,
            "data": data,
            "sent_at": datetime.utcnow().isoformat() + "Z",
        },
    }
    try:
        redis_client.conn.publish(keys.EVENTS_CHANNEL, json.dumps(event))
    except RedisError as e:
        # The data is already saved in the database, so the request must not fail because of this.
        logger.error("Event %s was not published: %s", event_type, e)
