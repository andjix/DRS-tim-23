"""Rating model (table ratings): a user's grade of a trail, from 1 to 5."""

from datetime import datetime
from typing import Any, Dict

from app.extensions import db

RATING_MIN = 1
RATING_MAX = 5


class Rating(db.Model):
    """One user rates one trail at most once; rating again changes the old value."""

    __tablename__ = "ratings"
    __table_args__ = (
        db.UniqueConstraint("user_id", "trail_id", name="uq_ratings_user_trail"),
        db.CheckConstraint(f"value BETWEEN {RATING_MIN} AND {RATING_MAX}", name="ck_ratings_value"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trail_id = db.Column(
        db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=False, index=True
    )
    value = db.Column(db.SmallInteger, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Rating data."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "trail_id": self.trail_id,
            "value": self.value,
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Rating user={self.user_id} trail={self.trail_id} value={self.value}>"
