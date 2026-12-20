"""Application factory: creates the Flask app and connects all extensions."""

from typing import Tuple, Type

from flask import Flask, Response, jsonify
from werkzeug.exceptions import HTTPException

from app.config import Config
from app.extensions import cors, db, jwt, migrate, redis_client, sock
from app.routes.health import health_bp


def create_app(config: Type[Config] = Config) -> Flask:
    """Creates the Flask application (application factory)."""
    app = Flask(__name__)
    app.config.from_object(config)

    db.init_app(app)
    migrate.init_app(app, db)
    redis_client.init_app(app)
    jwt.init_app(app)
    sock.init_app(app)
    cors.init_app(app, origins=app.config["CORS_ORIGINS"])

    app.register_blueprint(health_bp, url_prefix="/api")

    _register_error_handlers(app)

    return app


def _register_error_handlers(app: Flask) -> None:
    """Returns every error as JSON, so the client always gets the same format."""

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException) -> Tuple[Response, int]:
        """Handles 400, 404, 405... raised by Flask."""
        return jsonify({"error": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception) -> Tuple[Response, int]:
        """Handles any unexpected error as 500."""
        app.logger.exception("Unexpected error: %s", error)
        return jsonify({"error": "Internal server error"}), 500
