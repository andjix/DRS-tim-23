"""Routes of the logged-in user's profile."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify, request

from app.auth.decorators import get_current_user, login_required
from app.services.upload_service import UploadService
from app.services.user_service import UserService
from app.validation.validators import validate_profile

users_bp = Blueprint("users", __name__, url_prefix="/api/users/me")


def _user_service() -> UserService:
    """Creates the service with its dependencies."""
    return UserService(UploadService(current_app.config["UPLOAD_FOLDER"]))


@users_bp.route("", methods=["GET"])
@login_required
def get_me() -> Tuple[Response, int]:
    """My profile."""
    return jsonify(get_current_user().to_dict()), 200


@users_bp.route("", methods=["PUT"])
@login_required
def update_me() -> Tuple[Response, int]:
    """Changes all profile data."""
    data = validate_profile(request.get_json(silent=True) or {})
    user = _user_service().update_me(get_current_user(), data)
    return jsonify(user.to_dict()), 200


@users_bp.route("/image", methods=["PUT"])
@login_required
def set_image() -> Tuple[Response, int]:
    """Sets {image_path} as the profile image."""
    data = request.get_json(silent=True) or {}
    user = _user_service().set_profile_image(get_current_user(), data.get("image_path"))
    return jsonify(user.to_dict()), 200
