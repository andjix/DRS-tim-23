from flask import Blueprint, current_app, jsonify
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db, redis_client

health_bp = Blueprint("health", __name__)


def _database_ok():
    try:
        db.session.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        current_app.logger.exception("Baza nije dostupna")
        return False


def _redis_ok():
    try:
        return redis_client.conn.ping()
    except RedisError:
        current_app.logger.exception("Redis nije dostupan")
        return False


@health_bp.get("/health")
def health():
    """Stanje komponenti: 200 ako sve radi, 503 ako nešto ne radi."""
    status = {"engine": True, "database": _database_ok(), "redis": _redis_ok()}
    return jsonify(status), 200 if all(status.values()) else 503
