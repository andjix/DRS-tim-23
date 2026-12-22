"""Role request routes: the hiker sends a request, the admin lists and decides."""

from typing import Tuple

from flask import Blueprint, Response, jsonify, request

from app.auth.decorators import get_current_user, login_required, role_required
from app.models.user import ROLE_ADMIN, ROLE_HIKER
from app.services.role_request_service import RoleRequestService
from app.validation.role_request_validators import validate_rejection, validate_status_filter

role_requests_bp = Blueprint("role_requests", __name__, url_prefix="/api/role-requests")
admin_role_requests_bp = Blueprint(
    "admin_role_requests", __name__, url_prefix="/api/admin/role-requests"
)


@role_requests_bp.route("", methods=["POST"])
@role_required(ROLE_HIKER)
def create_role_request() -> Tuple[Response, int]:
    """Sends a request for the author role; 409 if one is already pending."""
    role_request = RoleRequestService().create_request(get_current_user())
    return jsonify(role_request.to_dict()), 201


@role_requests_bp.route("/me", methods=["GET"])
@login_required
def my_role_request() -> Tuple[Response, int]:
    """My last request with its status, or null if I never sent one."""
    role_request = RoleRequestService().my_latest(get_current_user())
    return jsonify(role_request.to_dict() if role_request is not None else None), 200


@admin_role_requests_bp.route("", methods=["GET"])
@role_required(ROLE_ADMIN)
def list_role_requests() -> Tuple[Response, int]:
    """All requests, or only those with ?status=pending|approved|rejected."""
    status = validate_status_filter(request.args.get("status"))
    role_requests = RoleRequestService().list_requests(status)
    return jsonify([role_request.to_admin_dict() for role_request in role_requests]), 200


@admin_role_requests_bp.route("/<int:request_id>/approve", methods=["POST"])
@role_required(ROLE_ADMIN)
def approve_role_request(request_id: int) -> Tuple[Response, int]:
    """Approves the request; the user becomes an author."""
    role_request = RoleRequestService().approve(request_id, get_current_user())
    return jsonify(role_request.to_admin_dict()), 200


@admin_role_requests_bp.route("/<int:request_id>/reject", methods=["POST"])
@role_required(ROLE_ADMIN)
def reject_role_request(request_id: int) -> Tuple[Response, int]:
    """Rejects the request with {reason}."""
    reason = validate_rejection(request.get_json(silent=True) or {})
    role_request = RoleRequestService().reject(request_id, get_current_user(), reason)
    return jsonify(role_request.to_admin_dict()), 200
