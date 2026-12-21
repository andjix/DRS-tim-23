"""Trail model (table trails) and its route steps (table trail_steps)."""

from datetime import datetime
from typing import Any, Dict, Optional

from app.extensions import db

TRAIL_TYPES = ("circular", "one_way", "summit", "ridge", "river", "other")
DIFFICULTIES = ("easy", "medium", "hard")


def image_url(image_path: Optional[str]) -> Optional[str]:
    """Public URL of an uploaded image (or None), same format as the user profile image."""
    if not image_path:
        return None
    return f"/api/uploads/{image_path}"


class Trail(db.Model):
    """Hiking trail published by an author. Only that author may edit or delete it."""

    __tablename__ = "trails"

    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(200), nullable=False)
    mountain_range = db.Column(db.String(100), nullable=False, index=True)
    trail_type = db.Column(db.String(20), nullable=False)
    length_km = db.Column(db.Numeric(6, 2), nullable=False)
    elevation_gain_m = db.Column(db.Integer, nullable=False)
    highest_point_m = db.Column(db.Integer, nullable=False)
    # Coordinates of the highest point are required: the weather forecast uses them.
    peak_lat = db.Column(db.Numeric(9, 6), nullable=False)
    peak_lon = db.Column(db.Numeric(9, 6), nullable=False)
    season = db.Column(db.String(100), nullable=False)
    start_time_of_day = db.Column(db.String(50), nullable=False)
    # Stored in minutes; the client shows and edits it as hours + minutes.
    estimated_duration_min = db.Column(db.Integer, nullable=False)
    difficulty = db.Column(db.String(10), nullable=False)
    group_size = db.Column(db.String(50), nullable=False)
    equipment = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    is_marked = db.Column(db.Boolean, nullable=False, default=False)
    has_water_source = db.Column(db.Boolean, nullable=False, default=False)
    has_mountain_hut = db.Column(db.Boolean, nullable=False, default=False)
    kid_friendly = db.Column(db.Boolean, nullable=False, default=False)
    pets_allowed = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    author = db.relationship("User")
    # delete-orphan: a step removed from the list is deleted, so an edit can replace all steps.
    # passive_deletes: when a trail is deleted, the database removes its steps (ON DELETE CASCADE).
    steps = db.relationship(
        "TrailStep",
        order_by="TrailStep.position",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def flags_dict(self) -> Dict[str, bool]:
        """Additional trail tags (marked, water source, mountain hut, kids, pets)."""
        return {
            "is_marked": self.is_marked,
            "has_water_source": self.has_water_source,
            "has_mountain_hut": self.has_mountain_hut,
            "kid_friendly": self.kid_friendly,
            "pets_allowed": self.pets_allowed,
        }

    def to_summary_dict(self) -> Dict[str, Any]:
        """Short data for the trail list (cards)."""
        return {
            "id": self.id,
            "name": self.name,
            "mountain_range": self.mountain_range,
            "trail_type": self.trail_type,
            "difficulty": self.difficulty,
            # jsonify does not know Decimal, so Numeric columns are returned as float.
            "length_km": float(self.length_km),
            "highest_point_m": self.highest_point_m,
            "estimated_duration_min": self.estimated_duration_min,
            "image_url": image_url(self.image_path),
            "author": self.author.to_public_dict(),
            "created_at": self.created_at.isoformat(),
        }

    def to_dict(self) -> Dict[str, Any]:
        """All trail data with the steps (trail detail page and the edit form)."""
        data = self.to_summary_dict()
        data.update({
            "elevation_gain_m": self.elevation_gain_m,
            "peak_lat": float(self.peak_lat),
            "peak_lon": float(self.peak_lon),
            "season": self.season,
            "start_time_of_day": self.start_time_of_day,
            "group_size": self.group_size,
            "equipment": self.equipment,
            "image_path": self.image_path,
            "steps": [step.to_dict() for step in self.steps],
            "updated_at": self.updated_at.isoformat(),
        })
        data.update(self.flags_dict())
        return data

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<Trail {self.id} {self.name}>"


class TrailStep(db.Model):
    """One section of the route description (steps are shown in the order of position)."""

    __tablename__ = "trail_steps"

    id = db.Column(db.Integer, primary_key=True)
    trail_id = db.Column(
        db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=False, index=True
    )
    position = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        """Step data for the trail detail."""
        return {
            "id": self.id,
            "position": self.position,
            "title": self.title,
            "description": self.description,
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<TrailStep {self.trail_id}#{self.position}>"
