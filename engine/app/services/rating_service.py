"""Rating logic: a user rates a trail from 1 to 5 (the author does not rate their own trail)."""

from typing import Any, Dict

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.errors import ApiError
from app.extensions import db
from app.models.rating import Rating
from app.models.user import User
from app.services.trail_service import TrailService


class RatingService:
    """Rating a trail; rating again changes the old value (one rating per user and trail)."""

    def __init__(self, trail_service: TrailService) -> None:
        """Receives the trail service, which finds the trail or raises 404."""
        self.trail_service = trail_service

    def rate(self, user: User, trail_id: int, value: int) -> Dict[str, Any]:
        """Saves the rating and returns {my_rating, avg_rating, ratings_count}."""
        trail = self.trail_service.get_trail(trail_id)
        if trail.author_id == user.id:
            raise ApiError("Autor ne može da oceni svoju stazu", 403)

        rating = Rating.query.filter_by(user_id=user.id, trail_id=trail.id).first()
        if rating is None:
            db.session.add(Rating(user_id=user.id, trail_id=trail.id, value=value))
        else:
            rating.value = value
        try:
            db.session.commit()
        except IntegrityError:
            # Two requests at the same time: the unique constraint stopped the second insert,
            # so the rating already exists and is only changed.
            db.session.rollback()
            rating = Rating.query.filter_by(user_id=user.id, trail_id=trail.id).first()
            rating.value = value
            db.session.commit()

        # TODO [P] (Anđelija, trail_cache): invalidate_trail_lists() - popular trails and top authors.
        return self.summary(trail.id, value)

    @staticmethod
    def summary(trail_id: int, my_rating: int) -> Dict[str, Any]:
        """Average and number of ratings of the trail, so the page can refresh the stars at once."""
        average, count = (
            db.session.query(func.avg(Rating.value), func.count(Rating.id))
            .filter(Rating.trail_id == trail_id)
            .one()
        )
        return {
            "my_rating": my_rating,
            "avg_rating": round(float(average), 2) if average is not None else None,
            "ratings_count": count,
        }
