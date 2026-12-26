"""Follow model (table follows): trails a user follows."""

from datetime import datetime

from app.extensions import db


class Follow(db.Model):
    """User - trail pair; followers get notifications about the trail."""

    __tablename__ = "follows"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), primary_key=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Follow user={self.user_id} trail={self.trail_id}>"
