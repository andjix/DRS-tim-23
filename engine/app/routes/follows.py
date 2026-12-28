"""Routes for following a trail."""

from typing import Tuple

from flask import Blueprint, Response, jsonify

from app.auth.decorators import get_current_user, login_required
from app.services.follow_service import FollowService
from app.services.trail_service import TrailService

follows_bp = Blueprint("follows", __name__, url_prefix="/api/trails/<int:trail_id>/follow")


@follows_bp.route("", methods=["GET"])
@login_required
def follow_state(trail_id: int) -> Tuple[Response, int]:
    """Do I follow the trail and how many followers it has."""
    return jsonify(FollowService(TrailService()).state(get_current_user(), trail_id)), 200


@follows_bp.route("", methods=["POST"])
@login_required
def follow_trail(trail_id: int) -> Tuple[Response, int]:
    """Follow the trail."""
    return jsonify(FollowService(TrailService()).follow(get_current_user(), trail_id)), 200


@follows_bp.route("", methods=["DELETE"])
@login_required
def unfollow_trail(trail_id: int) -> Tuple[Response, int]:
    """Stop following the trail."""
    return jsonify(FollowService(TrailService()).unfollow(get_current_user(), trail_id)), 200
