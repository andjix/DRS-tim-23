"""Shared objects. They are created here and bound to the app in create_app()."""

from typing import Optional

import redis
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_sock import Sock
from flask_sqlalchemy import SQLAlchemy


class RedisClient:
    """Thin wrapper, so Redis is bound to the app the same way as other extensions."""

    def __init__(self) -> None:
        """Creates the wrapper without a connection (init_app connects it)."""
        self.conn: Optional[redis.Redis] = None

    def init_app(self, app: Flask) -> None:
        """Creates the Redis connection from the app configuration."""
        self.conn = redis.Redis.from_url(
            app.config["REDIS_URL"],
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )


db = SQLAlchemy()
migrate = Migrate()
cors = CORS()
jwt = JWTManager()
sock = Sock()
redis_client = RedisClient()
