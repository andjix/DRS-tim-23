"""Comment model (table comments): title, text and an optional image from the trail."""

from datetime import datetime
from typing import Any, Dict

from app.extensions import db
from app.models.trail import image_url


class Comment(db.Model):
    """Comment of a user (author or hiker) on a trail."""

    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    trail_id = db.Column(
        db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(150), nullable=False)
    text = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    user = db.relationship("User")

    def to_dict(self) -> Dict[str, Any]:
        """Comment data with the public data of the user who wrote it."""
        return {
            "id": self.id,
            "trail_id": self.trail_id,
            "title": self.title,
            "text": self.text,
            "image_url": image_url(self.image_path),
            "user": self.user.to_public_dict(),
            # Stored in UTC; "Z" tells the browser that, so it shows the local time.
            "created_at": self.created_at.isoformat() + "Z",
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Comment {self.id} trail={self.trail_id}>"
