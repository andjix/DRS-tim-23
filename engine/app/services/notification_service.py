"""Notification logic: save a notification, send it live, list my notifications, mark them as read.

The service does not know about HTTP (no Flask request here), so the worker
container can use it too: it needs only the database, Redis and an app context.
"""

from datetime import datetime
from typing import List, Optional

from app.errors import ApiError
from app.extensions import db
from app.models.notification import Notification
from app.models.user import User
from app.websocket.events import publish_to_users

EVENT_NOTIFICATION_CREATED = "notification_created"
# The list shows only the newest notifications, so it stays short and fast.
MAX_LISTED = 50


def notify_users(
    user_ids: List[int],
    notification_type: str,
    title: str,
    message: str,
    trail_id: Optional[int] = None,
) -> None:
    """Saves a notification for every listed user and sends it live to those who are connected.

    Call it after the commit of your own data, because this function makes its own commit.
    """
    # A follower may have been deleted in the meantime; repeated ids are also removed here.
    receivers = db.session.query(User.id).filter(User.id.in_(user_ids)).all()
    # MySQL keeps whole seconds, so the live message has the same time as the saved one.
    created_at = datetime.utcnow().replace(microsecond=0)
    notifications = [
        Notification(
            user_id=user_id,
            type=notification_type,
            title=title,
            message=message,
            trail_id=trail_id,
            created_at=created_at,
        )
        for (user_id,) in receivers
    ]
    db.session.add_all(notifications)
    # flush gives the ids; the data is read before the commit, which would load every row again.
    db.session.flush()
    events = [(item.user_id, item.to_dict()) for item in notifications]
    db.session.commit()

    # After the commit, so nobody gets a notification that was not saved.
    for user_id, data in events:
        publish_to_users([user_id], EVENT_NOTIFICATION_CREATED, data)


class NotificationService:
    """Reading notifications. A user works only with their own notifications."""

    def list_mine(self, user: User, unread_only: bool = False) -> List[Notification]:
        """My newest notifications, the last one first."""
        query = Notification.query.filter_by(user_id=user.id)
        if unread_only:
            query = query.filter_by(is_read=False)
        return query.order_by(Notification.id.desc()).limit(MAX_LISTED).all()

    def count_unread(self, user: User) -> int:
        """Number of all my unread notifications (for the bell)."""
        return Notification.query.filter_by(user_id=user.id, is_read=False).count()

    def mark_read(self, user: User, notification_id: int) -> Notification:
        """Marks one notification as read; 404 if it does not exist or belongs to somebody else."""
        notification = Notification.query.filter_by(id=notification_id, user_id=user.id).first()
        if notification is None:
            raise ApiError("Obaveštenje ne postoji", 404)
        notification.is_read = True
        db.session.commit()
        return notification

    def mark_all_read(self, user: User) -> None:
        """Marks all my notifications as read, with one SQL query."""
        Notification.query.filter_by(user_id=user.id, is_read=False).update({"is_read": True})
        db.session.commit()
