"""Shared API error and JSON error handlers (same error format for the whole API).

Format: {"error": "Message for the user", "details": {"field": "problem"}}
"details" exists only for validation errors (400).
"""

import logging
from typing import Any, Dict, Optional, Tuple

from flask import Flask, Response, jsonify
from redis.exceptions import RedisError
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)

# User facing messages for errors raised by Flask itself.
_HTTP_MESSAGES = {
    400: "Neispravan zahtev",
    401: "Niste prijavljeni",
    403: "Nemate pravo pristupa",
    404: "Traženi resurs ne postoji",
    405: "Metoda nije dozvoljena",
    413: "Fajl je prevelik",
}


class ApiError(Exception):
    """Error that a service raises; the error handler turns it into a JSON response.

    Services raise it, routes do not catch it (less code, same format everywhere).
    `extra` adds fields next to "error", e.g. {"attempts_left": 2} or {"retry_after": 840}.
    """

    def __init__(
        self,
        message: str,
        status: int = 400,
        details: Optional[Dict[str, str]] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Creates the error with a message, an HTTP status and optional details."""
        super().__init__(message)
        self.message = message
        self.status = status
        self.details = details
        self.extra = extra or {}

    def to_dict(self) -> Dict[str, Any]:
        """Returns the JSON body of the error."""
        body: Dict[str, Any] = {"error": self.message}
        if self.details:
            body["details"] = self.details
        body.update(self.extra)
        return body


def error_response(message: str, status: int) -> Tuple[Response, int]:
    """Builds a JSON error response in the shared format."""
    return jsonify({"error": message}), status


def register_error_handlers(app: Flask) -> None:
    """Registers handlers, so every error is returned as JSON in the same format."""

    @app.errorhandler(ApiError)
    def handle_api_error(error: ApiError) -> Tuple[Response, int]:
        """Handles errors raised by services."""
        return jsonify(error.to_dict()), error.status

    @app.errorhandler(RedisError)
    def handle_redis_error(error: RedisError) -> Tuple[Response, int]:
        """Redis is down: login and token checks must not be bypassed, so 503."""
        logger.exception("Redis is not available: %s", error)
        return error_response("Servis je trenutno nedostupan, pokušajte ponovo", 503)

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException) -> Tuple[Response, int]:
        """Handles 400, 404, 405, 413... raised by Flask."""
        code = error.code or 500
        return error_response(_HTTP_MESSAGES.get(code, error.description or "Greška"), code)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception) -> Tuple[Response, int]:
        """Any other error is 500; details go only to the log, never to the user."""
        logger.exception("Unexpected error: %s", error)
        return error_response("Greška na serveru", 500)
