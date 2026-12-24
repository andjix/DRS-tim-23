"""Notification model (table notifications): messages a user sees in the list of notifications."""

from datetime import datetime
from typing import Any, Dict

from app.extensions import db

TYPE_ROLE_REQUEST_DECIDED = "role_request_decided"
TYPE_CROSSING_CREATED = "crossing_created"
TYPE_STORM_WARNING = "storm_warning"


class Notification(db.Model):
    """One message for one user. It stays in the table, so a user who was offline sees it later."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type = db.Column(db.String(30), nullable=False)
    # Longer than a trail name (200), because the title often contains it.
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    # Filled only when the notification is about a trail, so the client can link to it.
    trail_id = db.Column(
        db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=True, index=True
    )
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Notification data for the user who received it."""
        return {
            "id": self.id,
            "type": self.type,
            "title": self.title,
            "message": self.message,
            "trail_id": self.trail_id,
            "is_read": self.is_read,
            # Stored in UTC; "Z" tells the browser that, so it shows the local time.
            "created_at": self.created_at.isoformat() + "Z",
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Notification {self.id} user={self.user_id} {self.type}>"
