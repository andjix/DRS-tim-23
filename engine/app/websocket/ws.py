"""WebSocket route /ws?token=<JWT> (flask-sock, as in exercise 6).

The browser WebSocket cannot send the Authorization header, so the token is in
the address. The browser only listens; all changes still go through REST.
"""

import logging
from typing import Any, Optional, Tuple

from flask import request
from redis.exceptions import RedisError

from app.auth.decorators import decode_token_or_none
from app.extensions import db, redis_client, sock
from app.websocket.connections import listener, registry

logger = logging.getLogger(__name__)

# How often an open connection checks that the token is still valid.
TOKEN_CHECK_SECONDS = 60
# Standard WebSocket close codes.
CLOSE_POLICY_VIOLATION = 1008
CLOSE_TRY_LATER = 1013


def _identify(token: str) -> Optional[Tuple[int, str]]:
    """Returns (user id, role) for a valid token, otherwise None."""
    try:
        user = decode_token_or_none(token)
        return (user.id, user.role) if user is not None else None
    finally:
        # A WebSocket lives for hours; without this it would keep a database connection all the time.
        db.session.remove()


@sock.route("/ws")
def events_socket(ws: Any) -> None:
    """Keeps the connection open and registered until the browser leaves or the token expires."""
    token = request.args.get("token", "")
    try:
        identity = _identify(token)
        if identity is None:
            ws.close(CLOSE_POLICY_VIOLATION, "Token nije ispravan")
            return

        listener.start(redis_client.conn)
        registry.add(ws, *identity)
        # A role change also ends the loop; the browser then connects again with a new token.
        while _identify(token) == identity:
            ws.receive(timeout=TOKEN_CHECK_SECONDS)
        ws.close(CLOSE_POLICY_VIOLATION, "Sesija je istekla")
    except RedisError as e:
        logger.error("WebSocket closed, Redis is not available: %s", e)
        ws.close(CLOSE_TRY_LATER, "Servis je trenutno nedostupan")
    finally:
        registry.remove(ws)
