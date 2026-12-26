"""Trail log logic: create, edit and delete crossings, the record of a trail."""

from typing import Any, Dict, List

from app.errors import ApiError
from app.extensions import db
from app.models.crossing import Crossing
from app.models.user import User
from app.services.trail_service import TrailService
from app.services.upload_service import UploadService


class CrossingService:
    """Only the user who wrote an entry may change or delete it."""

    def __init__(self, trail_service: TrailService, upload_service: UploadService) -> None:
        """Receives the trail service (404) and the upload service (old images)."""
        self.trail_service = trail_service
        self.upload_service = upload_service

    def create(self, user: User, trail_id: int, data: Dict[str, Any]) -> Crossing:
        """Saves a new crossing (data is already validated)."""
        trail = self.trail_service.get_trail(trail_id)
        crossing = Crossing(trail_id=trail.id, user_id=user.id, **data)
        db.session.add(crossing)
        db.session.commit()
        return crossing

    def update(self, user: User, crossing_id: int, data: Dict[str, Any]) -> Crossing:
        """Replaces the data of my entry."""
        crossing = self._get_own(user, crossing_id)
        old_image = crossing.image_path
        for name, value in data.items():
            setattr(crossing, name, value)
        db.session.commit()
        self.upload_service.delete_upload(old_image)
        return crossing

    def delete(self, user: User, crossing_id: int) -> None:
        """Deletes my entry and its image."""
        crossing = self._get_own(user, crossing_id)
        image = crossing.image_path
        db.session.delete(crossing)
        db.session.commit()
        self.upload_service.delete_upload(image)

    def list_for_trail(self, trail_id: int) -> Dict[str, Any]:
        """All crossings of a trail (newest first) and the fastest one."""
        trail = self.trail_service.get_trail(trail_id)
        query = Crossing.query.filter_by(trail_id=trail.id)
        items = query.order_by(Crossing.crossed_on.desc(), Crossing.id.desc()).all()
        # With the same duration the earlier crossing keeps the record.
        fastest = query.order_by(Crossing.duration_minutes, Crossing.crossed_on, Crossing.id).first()
        return {
            "items": [crossing.to_dict() for crossing in items],
            "fastest": None if fastest is None else fastest.to_dict(),
        }

    @staticmethod
    def list_mine(user: User) -> List[Dict[str, Any]]:
        """My crossings, the newest first."""
        crossings = (
            Crossing.query.filter_by(user_id=user.id)
            .order_by(Crossing.crossed_on.desc(), Crossing.id.desc())
            .all()
        )
        return [crossing.to_dict() for crossing in crossings]

    @staticmethod
    def _get_own(user: User, crossing_id: int) -> Crossing:
        """Returns my crossing, or raises 404 / 403."""
        crossing = db.session.get(Crossing, crossing_id)
        if crossing is None:
            raise ApiError("Zapis ne postoji", 404)
        if crossing.user_id != user.id:
            raise ApiError("Možete menjati samo svoje zapise", 403)
        return crossing
