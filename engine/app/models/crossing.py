"""Crossing model (table crossings): one entry of a user's trail log."""

from datetime import datetime
from typing import Any, Dict

from app.extensions import db
from app.models.trail import image_url

WEATHER_CONDITIONS = ("sunny", "cloudy", "rain", "snow", "fog")


class Crossing(db.Model):
    """A user walked a trail on a given day; the same trail can be logged many times."""

    __tablename__ = "crossings"

    id = db.Column(db.Integer, primary_key=True)
    trail_id = db.Column(
        db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crossed_on = db.Column(db.Date, nullable=False)
    # Stored in minutes; the client shows and edits it as hours + minutes.
    duration_minutes = db.Column(db.Integer, nullable=False)
    distance_km = db.Column(db.Numeric(6, 2), nullable=False)
    weather = db.Column(db.String(10), nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    user = db.relationship("User")
    trail = db.relationship("Trail")

    def to_dict(self) -> Dict[str, Any]:
        """Crossing data with the user and the trail name."""
        return {
            "id": self.id,
            "trail_id": self.trail_id,
            "trail_name": self.trail.name,
            "user": self.user.to_public_dict(),
            "crossed_on": self.crossed_on.isoformat(),
            "duration_minutes": self.duration_minutes,
            "distance_km": float(self.distance_km),
            "weather": self.weather,
            "image_path": self.image_path,
            "image_url": image_url(self.image_path),
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Crossing {self.id} user={self.user_id} trail={self.trail_id}>"