"""Application factory: creates the Flask app and connects all extensions."""

from typing import Type

from flask import Flask

from app.auth.decorators import init_jwt_callbacks
from app.config import Config
from app.errors import register_error_handlers
from app.extensions import cors, db, jwt, migrate, redis_client, sock
from app.models import User  # noqa: F401  (loads every model, so Flask-Migrate sees all tables)
from app.routes.auth import auth_bp
from app.routes.admin import admin_bp
from app.routes.authors import authors_bp
from app.routes.favorites import favorites_bp
from app.routes.health import health_bp
from app.routes.notifications import notifications_bp
from app.routes.reports import reports_bp
from app.routes.role_requests import admin_role_requests_bp, role_requests_bp
from app.routes.trails import trails_bp
from app.routes.uploads import uploads_bp
from app.routes.users import users_bp
from app.routes.weather import weather_bp
from app.routes.crossings import crossings_bp
from app.routes.follows import follows_bp
from app.seed import register_seed_command
from app.websocket import ws  # noqa: F401  (registers the /ws route on sock before init_app)


def create_app(config: Type[Config] = Config) -> Flask:
    """Creates the Flask application (application factory)."""
    app = Flask(__name__)
    app.config.from_object(config)

    db.init_app(app)
    migrate.init_app(app, db)
    redis_client.init_app(app)
    jwt.init_app(app)
    init_jwt_callbacks(jwt)
    sock.init_app(app)
    cors.init_app(app, origins=app.config["CORS_ORIGINS"])

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp)
    app.register_blueprint(role_requests_bp)
    app.register_blueprint(admin_role_requests_bp)
    app.register_blueprint(trails_bp)
    app.register_blueprint(favorites_bp)
    app.register_blueprint(uploads_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(authors_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(crossings_bp)
    app.register_blueprint(follows_bp)
    
    register_error_handlers(app)
    register_seed_command(app)

    return app