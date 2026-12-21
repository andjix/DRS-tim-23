"""Authentication logic: registration, login with blocking, logout, new token after a role change.

The service does not know about HTTP (no Flask request here). Redis and the
configuration are passed through the constructor (SOLID "D"), so a test can
give a fake Redis.
"""

import time
from typing import Any, Dict, Mapping

import redis
from flask_jwt_extended import create_access_token
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.cache import keys
from app.errors import ApiError
from app.extensions import db
from app.models.user import ROLE_HIKER, User

WRONG_CREDENTIALS = "Pogrešan imejl ili lozinka"


class AuthService:
    """Registration, login, logout and refreshing the role in the token."""

    def __init__(self, redis_conn: redis.Redis, config: Mapping[str, Any]) -> None:
        """Receives the Redis connection and the app configuration."""
        self.redis = redis_conn
        self.max_attempts = int(config["LOGIN_MAX_ATTEMPTS"])
        self.block_seconds = int(config["LOGIN_BLOCK_SECONDS"])

    def register(self, data: Dict[str, Any]) -> User:
        """Creates a new user with the hiker role (data is already validated)."""
        if User.query.filter_by(email=data["email"]).first() is not None:
            raise ApiError("Imejl je već zauzet", 409, details={"email": "Imejl je već zauzet"})

        user = User(
            first_name=data["first_name"],
            last_name=data["last_name"],
            email=data["email"],
            password_hash=generate_password_hash(data["password"]),
            birth_date=data["birth_date"],
            gender=data["gender"],
            country=data["country"],
            street=data["street"],
            street_number=data["street_number"],
            role=ROLE_HIKER,
        )
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            # Two registrations with the same email at the same time: the unique index stops the second one.
            db.session.rollback()
            raise ApiError("Imejl je već zauzet", 409, details={"email": "Imejl je već zauzet"})
        return user

    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Checks the credentials and returns {token, user}.

        A wrong email and a wrong password give the same message, so nobody can
        find out which emails exist. After LOGIN_MAX_ATTEMPTS failures the email
        is blocked for LOGIN_BLOCK_SECONDS (Redis key with TTL).
        """
        lock_ttl = self.redis.ttl(keys.login_lock(email))
        if lock_ttl > 0:
            raise self._blocked_error(lock_ttl)

        user = User.query.filter_by(email=email).first()
        if user is None or not check_password_hash(user.password_hash, password):
            self._register_failure(email)

        self.redis.delete(keys.login_fail(email))
        return {"token": self.create_token(user), "user": user.to_dict()}

    def logout(self, jti: str, expires_at: int) -> None:
        """Puts the token on the blacklist until it would expire by itself."""
        seconds_left = int(expires_at - time.time())
        if seconds_left > 0:
            self.redis.set(keys.jwt_blacklist(jti), 1, ex=seconds_left)

    def refresh_role(self, user: User, jti: str, expires_at: int) -> Dict[str, Any]:
        """Returns a new token with the role from the database; the old token is blacklisted."""
        self.logout(jti, expires_at)
        return {"token": self.create_token(user), "user": user.to_dict()}

    @staticmethod
    def create_token(user: User) -> str:
        """JWT with the user id in "sub" (string) and the role as an extra claim."""
        return create_access_token(identity=str(user.id), additional_claims={"role": user.role})

    def _register_failure(self, email: str) -> None:
        """Counts a failed login and always raises: 401 with attempts left, or 429 when blocked."""
        fail_key = keys.login_fail(email)
        pipe = self.redis.pipeline()
        pipe.incr(fail_key)
        pipe.expire(fail_key, self.block_seconds)
        failures = pipe.execute()[0]

        if failures >= self.max_attempts:
            self.redis.set(keys.login_lock(email), 1, ex=self.block_seconds)
            self.redis.delete(fail_key)
            raise self._blocked_error(self.block_seconds)

        raise ApiError(WRONG_CREDENTIALS, 401, extra={"attempts_left": self.max_attempts - failures})

    @staticmethod
    def _blocked_error(seconds_left: int) -> ApiError:
        """429 error with the number of seconds until the block ends."""
        minutes = (seconds_left + 59) // 60
        return ApiError(
            f"Previše neuspešnih pokušaja. Nalog je blokiran još {minutes} min.",
            429,
            extra={"retry_after": seconds_left},
        )
