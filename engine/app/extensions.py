"""Deljeni objekti. Prave se ovde, a povezuju sa aplikacijom u create_app()."""

import redis
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy


class RedisClient:
    """Tanak omotač, da se Redis povezuje isto kao i ostale ekstenzije."""

    def __init__(self):
        self.conn = None

    def init_app(self, app):
        self.conn = redis.Redis.from_url(
            app.config["REDIS_URL"],
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )


db = SQLAlchemy()
migrate = Migrate()
cors = CORS()
redis_client = RedisClient()
