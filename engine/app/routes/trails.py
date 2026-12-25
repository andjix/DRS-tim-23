"""Trail routes: list, most popular, detail, create, edit, delete, rating, favorite and comments."""

from typing import Optional, Tuple

from flask import Blueprint, Response, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError

from app.auth.decorators import get_current_user, login_required, role_required
from app.extensions import db
from app.models.user import ROLE_AUTHOR, User
from app.services.comment_service import CommentService
from app.services.favorite_service import FavoriteService
from app.services.popular_service import PopularService
from app.services.rating_service import RatingService
from app.services.trail_service import TrailService
from app.services.upload_service import UploadService
from app.validation.trail_validators import (
    validate_comment,
    validate_page,
    validate_rating,
    validate_trail,
)

trails_bp = Blueprint("trails", __name__, url_prefix="/api/trails")


def _optional_user() -> Optional[User]:
    """Logged-in user if the request has a valid token, otherwise None (public routes).

    A missing, expired or logged out token does not stop a public page;
    the visitor is then simply treated as not logged in.
    """
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
    except (JWTExtendedException, PyJWTError):
        return None
    if identity is None:
        return None
    try:
        return db.session.get(User, int(identity))
    except (TypeError, ValueError):
        return None


def _trail_service_with_uploads() -> TrailService:
    """Trail service that can also delete images."""
    return TrailService(UploadService(current_app.config["UPLOAD_FOLDER"]))


@trails_bp.route("", methods=["GET"])
def list_trails() -> Tuple[Response, int]:
    """One page of trails: {items, page, pages, total}."""
    page = validate_page(request.args.get("page", type=int))
    return jsonify(TrailService().list_trails(page)), 200


@trails_bp.route("/popular", methods=["GET"])
def popular_trails() -> Tuple[Response, int]:
    """Most popular trails: {items, cached}; "cached" shows if the list came from Redis."""
    service = PopularService(
        current_app.config["POPULAR_TRAILS_CACHE_SECONDS"],
        current_app.config["POPULAR_TRAILS_LIMIT"],
    )
    items, cached = service.popular_trails()
    return jsonify({"items": items, "cached": cached}), 200


@trails_bp.route("/<int:trail_id>", methods=["GET"])
def get_trail(trail_id: int) -> Tuple[Response, int]:
    """Trail detail; with a token it also has my_rating, is_favorite and is_owner."""
    return jsonify(TrailService().get_detail(trail_id, _optional_user())), 200


@trails_bp.route("", methods=["POST"])
@role_required(ROLE_AUTHOR)
def create_trail() -> Tuple[Response, int]:
    """Creates a new trail for the logged-in author."""
    data = validate_trail(request.get_json(silent=True) or {})
    trail = TrailService().create(get_current_user(), data)
    return jsonify(trail.to_dict()), 201


@trails_bp.route("/<int:trail_id>", methods=["PUT"])
@login_required
def update_trail(trail_id: int) -> Tuple[Response, int]:
    """Replaces the trail data; only the author of this trail (403 otherwise)."""
    data = validate_trail(request.get_json(silent=True) or {})
    trail = _trail_service_with_uploads().update(get_current_user(), trail_id, data)
    return jsonify(trail.to_dict()), 200


@trails_bp.route("/<int:trail_id>", methods=["DELETE"])
@login_required
def delete_trail(trail_id: int) -> Tuple[str, int]:
    """Deletes the trail; only the author of this trail (403 otherwise)."""
    _trail_service_with_uploads().delete(get_current_user(), trail_id)
    return "", 204


@trails_bp.route("/<int:trail_id>/rating", methods=["PUT"])
@login_required
def rate_trail(trail_id: int) -> Tuple[Response, int]:
    """Rates the trail with {value: 1..5}; the author cannot rate their own trail (403)."""
    value = validate_rating(request.get_json(silent=True) or {})
    result = RatingService(TrailService()).rate(get_current_user(), trail_id, value)
    return jsonify(result), 200


@trails_bp.route("/<int:trail_id>/favorite", methods=["POST"])
@login_required
def add_favorite(trail_id: int) -> Tuple[Response, int]:
    """Adds the trail to my favorites: {is_favorite, favorites_count}."""
    result = FavoriteService(TrailService()).add(get_current_user(), trail_id)
    return jsonify(result), 200


@trails_bp.route("/<int:trail_id>/favorite", methods=["DELETE"])
@login_required
def remove_favorite(trail_id: int) -> Tuple[Response, int]:
    """Removes the trail from my favorites: {is_favorite, favorites_count}."""
    result = FavoriteService(TrailService()).remove(get_current_user(), trail_id)
    return jsonify(result), 200


@trails_bp.route("/<int:trail_id>/comments", methods=["GET"])
def list_comments(trail_id: int) -> Tuple[Response, int]:
    """Comments of the trail, the newest first (public)."""
    return jsonify(CommentService(TrailService()).list_for_trail(trail_id)), 200


@trails_bp.route("/<int:trail_id>/comments", methods=["POST"])
@login_required
def create_comment(trail_id: int) -> Tuple[Response, int]:
    """Leaves a comment {title, text, image_path?} on the trail."""
    data = validate_comment(request.get_json(silent=True) or {})
    comment = CommentService(TrailService()).create(get_current_user(), trail_id, data)
    return jsonify(comment.to_dict()), 201