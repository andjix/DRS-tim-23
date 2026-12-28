"""Routes of the trail log."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify, request

from app.auth.decorators import get_current_user, login_required
from app.services.crossing_service import CrossingService
from app.services.trail_service import TrailService
from app.services.upload_service import UploadService
from app.validation.crossing_validators import validate_crossing

crossings_bp = Blueprint("crossings", __name__, url_prefix="/api")


def _crossing_service() -> CrossingService:
    """Creates the service with its dependencies."""
    return CrossingService(TrailService(), UploadService(current_app.config["UPLOAD_FOLDER"]))


@crossings_bp.route("/trails/<int:trail_id>/crossings", methods=["GET"])
def list_for_trail(trail_id: int) -> Tuple[Response, int]:
    """Crossings of a trail: {items, fastest} (public)."""
    return jsonify(_crossing_service().list_for_trail(trail_id)), 200


@crossings_bp.route("/trails/<int:trail_id>/crossings", methods=["POST"])
@login_required
def create_crossing(trail_id: int) -> Tuple[Response, int]:
    """Writes a new crossing into my log."""
    data = validate_crossing(request.get_json(silent=True) or {})
    crossing = _crossing_service().create(get_current_user(), trail_id, data)
    return jsonify(crossing.to_dict()), 201


@crossings_bp.route("/users/me/crossings", methods=["GET"])
@login_required
def my_crossings() -> Tuple[Response, int]:
    """My crossings."""
    return jsonify(_crossing_service().list_mine(get_current_user())), 200


@crossings_bp.route("/crossings/<int:crossing_id>", methods=["PUT"])
@login_required
def update_crossing(crossing_id: int) -> Tuple[Response, int]:
    """Changes my entry."""
    data = validate_crossing(request.get_json(silent=True) or {})
    crossing = _crossing_service().update(get_current_user(), crossing_id, data)
    return jsonify(crossing.to_dict()), 200


@crossings_bp.route("/crossings/<int:crossing_id>", methods=["DELETE"])
@login_required
def delete_crossing(crossing_id: int) -> Tuple[str, int]:
    """Deletes my entry."""
    _crossing_service().delete(get_current_user(), crossing_id)
    return "", 204