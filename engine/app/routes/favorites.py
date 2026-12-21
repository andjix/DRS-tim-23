"""Routes of the logged-in user's favorite trails."""

from typing import Tuple

from flask import Blueprint, Response, jsonify

from app.auth.decorators import get_current_user, login_required
from app.services.favorite_service import FavoriteService
from app.services.trail_service import TrailService

favorites_bp = Blueprint("favorites", __name__, url_prefix="/api/users/me")


@favorites_bp.route("/favorites", methods=["GET"])
@login_required
def my_favorites() -> Tuple[Response, int]:
    """My favorite trails, the last added first."""
    return jsonify(FavoriteService(TrailService()).list_mine(get_current_user())), 200
