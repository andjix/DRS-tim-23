"""Health check of the Engine, the database and Redis."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db, redis_client

health_bp = Blueprint("health", __name__)


def _database_ok() -> bool:
    """Returns True if the database answers a simple query."""
    try:
        db.session.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        current_app.logger.exception("Database is not available")
        return False


def _redis_ok() -> bool:
    """Returns True if Redis answers PING."""
    try:
        return bool(redis_client.conn.ping())
    except RedisError:
        current_app.logger.exception("Redis is not available")
        return False


@health_bp.route("/health", methods=["GET"])
def health() -> Tuple[Response, int]:
    """Component status: 200 if everything works, 503 if something does not."""
    status = {"engine": True, "database": _database_ok(), "redis": _redis_ok()}
    return jsonify(status), 200 if all(status.values()) else 503
