"""Favorites logic: add a trail to my favorites, remove it, list my favorites."""

from typing import Any, Dict, List

from sqlalchemy.exc import IntegrityError

from app.cache.trail_cache import invalidate_trail_lists
from app.extensions import db
from app.models.favorite import Favorite
from app.models.user import User
from app.services.trail_service import TrailService


class FavoriteService:
    """Add and remove are idempotent: doing them twice gives the same result, not an error."""

    def __init__(self, trail_service: TrailService) -> None:
        """Receives the trail service, which finds the trail or raises 404."""
        self.trail_service = trail_service

    def add(self, user: User, trail_id: int) -> Dict[str, Any]:
        """Adds the trail to the user's favorites (nothing happens if it is already there)."""
        trail = self.trail_service.get_trail(trail_id)
        # Favorite has a composite primary key: (user_id, trail_id).
        if db.session.get(Favorite, (user.id, trail.id)) is None:
            db.session.add(Favorite(user_id=user.id, trail_id=trail.id))
            try:
                db.session.commit()
            except IntegrityError:
                # The same trail was added by a parallel request; the result is the same.
                db.session.rollback()
        # The number of favorites decides between popular trails with the same rating.
        invalidate_trail_lists()
        return self._state(trail.id, True)

    def remove(self, user: User, trail_id: int) -> Dict[str, Any]:
        """Removes the trail from the user's favorites (nothing happens if it is not there)."""
        trail = self.trail_service.get_trail(trail_id)
        favorite = db.session.get(Favorite, (user.id, trail.id))
        if favorite is not None:
            db.session.delete(favorite)
            db.session.commit()
        invalidate_trail_lists()
        return self._state(trail.id, False)

    @staticmethod
    def list_mine(user: User) -> List[Dict[str, Any]]:
        """My favorite trails, the last added first."""
        favorites = (
            Favorite.query.filter_by(user_id=user.id)
            .order_by(Favorite.created_at.desc())
            .all()
        )
        return [favorite.to_dict() for favorite in favorites]

    @staticmethod
    def _state(trail_id: int, is_favorite: bool) -> Dict[str, Any]:
        """New state of the favorite button: {is_favorite, favorites_count}."""
        return {
            "is_favorite": is_favorite,
            "favorites_count": Favorite.query.filter_by(trail_id=trail_id).count(),
        }
