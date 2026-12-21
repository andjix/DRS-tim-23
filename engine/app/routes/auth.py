"""Auth routes: registration, login, logout, new token after a role change."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify, request
from flask_jwt_extended import get_jwt

from app.auth.decorators import get_current_user, login_required
from app.extensions import redis_client
from app.services.auth_service import AuthService
from app.validation.validators import validate_login, validate_registration

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _auth_service() -> AuthService:
    """Creates the service with its dependencies (Redis and the configuration)."""
    return AuthService(redis_client.conn, current_app.config)


@auth_bp.route("/register", methods=["POST"])
def register() -> Tuple[Response, int]:
    """Registers a new user with the hiker role."""
    data = validate_registration(request.get_json(silent=True) or {})
    user = _auth_service().register(data)
    return jsonify(user.to_dict()), 201


@auth_bp.route("/login", methods=["POST"])
def login() -> Tuple[Response, int]:
    """Returns {token, user}; 401 with attempts_left, 429 with retry_after."""
    data = validate_login(request.get_json(silent=True) or {})
    result = _auth_service().login(data["email"], data["password"])
    return jsonify(result), 200


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout() -> Tuple[str, int]:
    """Puts the current token on the blacklist."""
    claims = get_jwt()
    _auth_service().logout(claims["jti"], claims["exp"])
    return "", 204


@auth_bp.route("/refresh-role", methods=["POST"])
@login_required
def refresh_role() -> Tuple[Response, int]:
    """New token with the role from the database (after the admin changes the role)."""
    claims = get_jwt()
    result = _auth_service().refresh_role(get_current_user(), claims["jti"], claims["exp"])
    return jsonify(result), 200
