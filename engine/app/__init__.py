from flask import Flask

from app.api.health import health_bp
from app.config import Config
from app.extensions import cors, db, migrate, redis_client


def create_app(config=Config):
    """Pravi Flask aplikaciju (application factory)."""
    app = Flask(__name__)
    app.config.from_object(config)

    db.init_app(app)
    migrate.init_app(app, db)
    redis_client.init_app(app)
    cors.init_app(app, origins=app.config["CORS_ORIGINS"])

    app.register_blueprint(health_bp, url_prefix="/api")

    return app
