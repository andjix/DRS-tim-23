"""Admin routes: list and delete users."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify, request

from app.auth.decorators import get_current_user, role_required
from app.models.user import ROLE_ADMIN
from app.services.admin_service import AdminService
from app.services.upload_service import UploadService

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _admin_service() -> AdminService:
    """Creates the service with its dependencies."""
    return AdminService(UploadService(current_app.config["UPLOAD_FOLDER"]))


@admin_bp.route("/users", methods=["GET"])
@role_required(ROLE_ADMIN)
def list_users() -> Tuple[Response, int]:
    """Users: ?search=&role=&page= -> {items, page, pages, total}."""
    search = request.args.get("search", "").strip()
    role = request.args.get("role", "")
    page = max(1, request.args.get("page", default=1, type=int))
    return jsonify(_admin_service().list_users(search, role, page)), 200


@admin_bp.route("/users/<int:user_id>", methods=["DELETE"])
@role_required(ROLE_ADMIN)
def delete_user(user_id: int) -> Tuple[str, int]:
    """Deletes a user account."""
    _admin_service().delete_user(get_current_user(), user_id)
    return "", 204

@admin_bp.route("/stats", methods=["GET"])
@role_required(ROLE_ADMIN)
def stats() -> Tuple[Response, int]:
    """Number of users (hikers and authors), trails and crossings."""
    return jsonify(_admin_service().stats()), 200