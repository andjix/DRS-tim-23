"""Route protection: login_required, role_required, get_current_user, decode_token_or_none.

JWT is handled by flask-jwt-extended (not from the exercises): it checks the
signature and expiry of the token and has a ready hook for the blacklist in Redis.
The role is always checked against the database, not only the token, so a
deleted user or a changed role takes effect immediately.
"""

import logging
from functools import wraps
from typing import Any, Callable, Dict, Optional, Tuple

from flask import Response, g
from flask_jwt_extended import JWTManager, decode_token, get_jwt, verify_jwt_in_request
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError

from app.cache import keys
from app.errors import ApiError, error_response
from app.extensions import db, redis_client
from app.models.user import User

logger = logging.getLogger(__name__)


def is_token_revoked(jti: str) -> bool:
    """True if the token was logged out (its jti is on the blacklist in Redis)."""
    return redis_client.conn.exists(keys.jwt_blacklist(jti)) > 0


def _load_user(identity: Any) -> Optional[User]:
    """Loads the user from the token's "sub" claim (None if it does not exist anymore)."""
    try:
        return db.session.get(User, int(identity))
    except (TypeError, ValueError):
        return None


def _load_current_user() -> User:
    """Checks the token from the Authorization header and stores the user in g."""
    verify_jwt_in_request()
    user = _load_user(get_jwt().get("sub"))
    if user is None:
        raise ApiError("Korisnik više ne postoji", 401)
    g.current_user = user
    return user


def login_required(func: Callable) -> Callable:
    """Lets the request through only with a valid token that is not logged out."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Checks the token, then calls the route."""
        _load_current_user()
        return func(*args, **kwargs)

    return wrapper


def role_required(*roles: str) -> Callable:
    """Lets through only the listed roles, e.g. role_required("author", "admin")."""

    def decorator(func: Callable) -> Callable:
        """Wraps the route with the token and role check."""

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """Checks the token and the role from the database, then calls the route."""
            user = _load_current_user()
            if user.role not in roles:
                raise ApiError("Nemate pravo pristupa", 403)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def get_current_user() -> User:
    """Returns the logged-in user (only inside a route with login_required / role_required)."""
    user = g.get("current_user")
    if user is None:
        raise RuntimeError("get_current_user() used on a route without login_required")
    return user


def decode_token_or_none(token: str) -> Optional[User]:
    """Returns the user for a raw token, or None (used by WebSocket, where there are no headers).

    Same checks as REST: signature, expiry, blacklist and the user still exists.
    """
    if not token:
        return None
    try:
        claims = decode_token(token)
    except (JWTExtendedException, PyJWTError):
        return None
    if is_token_revoked(claims["jti"]):
        return None
    return _load_user(claims.get("sub"))


def init_jwt_callbacks(jwt: JWTManager) -> None:
    """Connects the blacklist check and returns JWT errors in the shared JSON format."""

    @jwt.token_in_blocklist_loader
    def check_blacklist(jwt_header: Dict[str, Any], jwt_payload: Dict[str, Any]) -> bool:
        """Called by flask-jwt-extended for every protected request."""
        return is_token_revoked(jwt_payload["jti"])

    @jwt.unauthorized_loader
    def missing_token(reason: str) -> Tuple[Response, int]:
        """No Authorization header."""
        return error_response("Niste prijavljeni", 401)

    @jwt.invalid_token_loader
    def invalid_token(reason: str) -> Tuple[Response, int]:
        """Token is damaged or signed with another key."""
        return error_response("Token nije ispravan", 401)

    @jwt.expired_token_loader
    def expired_token(jwt_header: Dict[str, Any], jwt_payload: Dict[str, Any]) -> Tuple[Response, int]:
        """Token has expired."""
        return error_response("Sesija je istekla, prijavite se ponovo", 401)

    @jwt.revoked_token_loader
    def revoked_token(jwt_header: Dict[str, Any], jwt_payload: Dict[str, Any]) -> Tuple[Response, int]:
        """Token is on the blacklist (the user logged out)."""
        return error_response("Odjavljeni ste, prijavite se ponovo", 401)
