"""RoleRequest model (table role_requests): a hiker asks the admin for the author role."""

from datetime import datetime
from typing import Any, Dict

from app.extensions import db

STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
REQUEST_STATUSES = (STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED)


class RoleRequest(db.Model):
    """One request of one user. Decided requests stay in the table as history."""

    __tablename__ = "role_requests"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status = db.Column(db.String(10), nullable=False, default=STATUS_PENDING, index=True)
    # Filled only when the admin rejects the request.
    rejection_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    decided_at = db.Column(db.DateTime, nullable=True)
    # SET NULL: the decision stays even if the admin account is deleted.
    decided_by = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Two foreign keys point to users, so SQLAlchemy must know which one this is.
    user = db.relationship("User", foreign_keys=[user_id])

    def to_dict(self) -> Dict[str, Any]:
        """Request data for the user who sent it."""
        return {
            "id": self.id,
            "status": self.status,
            "rejection_reason": self.rejection_reason,
            # Stored in UTC; "Z" tells the browser that, so it shows the local time.
            "created_at": self.created_at.isoformat() + "Z",
            "decided_at": self.decided_at.isoformat() + "Z" if self.decided_at else None,
        }

    def to_admin_dict(self) -> Dict[str, Any]:
        """Request data with the user who sent it (admin list)."""
        data = self.to_dict()
        data["user"] = {
            "id": self.user.id,
            "first_name": self.user.first_name,
            "last_name": self.user.last_name,
            "email": self.user.email,
        }
        return data

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<RoleRequest {self.id} user={self.user_id} {self.status}>"
