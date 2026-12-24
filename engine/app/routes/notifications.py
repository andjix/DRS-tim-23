"""Notification routes: my list, mark one or all as read. New ones arrive over the WebSocket."""

from typing import Tuple

from flask import Blueprint, Response, jsonify, request

from app.auth.decorators import get_current_user, login_required
from app.services.notification_service import NotificationService

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notifications_bp.route("", methods=["GET"])
@login_required
def list_notifications() -> Tuple[Response, int]:
    """My newest notifications: {items, unread_count}; ?unread=1 returns only the unread ones."""
    user = get_current_user()
    service = NotificationService()
    notifications = service.list_mine(user, unread_only=request.args.get("unread") == "1")
    return jsonify({
        "items": [notification.to_dict() for notification in notifications],
        # All unread ones, also those that are too old for the list.
        "unread_count": service.count_unread(user),
    }), 200


@notifications_bp.route("/<int:notification_id>/read", methods=["POST"])
@login_required
def mark_notification_read(notification_id: int) -> Tuple[Response, int]:
    """Marks one of my notifications as read."""
    notification = NotificationService().mark_read(get_current_user(), notification_id)
    return jsonify(notification.to_dict()), 200


@notifications_bp.route("/read-all", methods=["POST"])
@login_required
def mark_all_notifications_read() -> Tuple[str, int]:
    """Marks all my notifications as read."""
    NotificationService().mark_all_read(get_current_user())
    return "", 204
