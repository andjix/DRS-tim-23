"""Favorite model (table favorites): trails a user added to the favorites list."""

from datetime import datetime
from typing import Any, Dict

from app.extensions import db


class Favorite(db.Model):
    """User - trail pair; the composite primary key does not allow the same trail twice."""

    __tablename__ = "favorites"

    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    trail_id = db.Column(
        db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), primary_key=True
    )
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    trail = db.relationship("Trail")

    def to_dict(self) -> Dict[str, Any]:
        """Favorite with the short trail data (favorites page)."""
        return {
            "trail": self.trail.to_summary_dict(),
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Favorite user={self.user_id} trail={self.trail_id}>"
