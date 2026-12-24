"""Public author profile: basic data, statistics and the trails the author published."""

from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func

from app.errors import ApiError
from app.extensions import db
from app.models.rating import Rating
from app.models.trail import Trail
from app.models.user import ROLE_AUTHOR, User


class AuthorService:
    """Data for the page of one author."""

    def author_profile(self, author_id: int) -> Dict[str, Any]:
        """Everything the profile page shows; 404 if the user does not exist or is not an author."""
        author = db.session.get(User, author_id)
        if author is None or author.role != ROLE_AUTHOR:
            raise ApiError("Autor ne postoji", 404)

        trails = self._trails_with_ratings(author.id)
        avg_rating, ratings_count = self._rating_stats(author.id)

        # to_public_dict() has no email, address or birth date, because the page is public.
        profile = author.to_public_dict()
        profile.update({
            "trails_count": len(trails),
            "avg_rating": avg_rating,
            "ratings_count": ratings_count,
            "trails": trails,
        })
        # TODO [P] (Jeftić): highest climbed peak, from the crossings (waits for Rodić's table).
        return profile

    @staticmethod
    def _rating_stats(author_id: int) -> Tuple[Optional[float], int]:
        """Average and number of all ratings of the author's trails (same rule as the top authors).

        The average is None when nobody has rated the author's trails yet.
        """
        average, count = (
            db.session.query(func.avg(Rating.value), func.count(Rating.id))
            .join(Trail, Rating.trail_id == Trail.id)
            .filter(Trail.author_id == author_id)
            .one()
        )
        return (round(float(average), 2) if average is not None else None), count

    @staticmethod
    def _trails_with_ratings(author_id: int) -> List[Dict[str, Any]]:
        """All trails of the author (newest first) with their ratings, in one SQL query.

        The outer join keeps the trails without ratings; their average is None.
        """
        rows = (
            db.session.query(Trail, func.avg(Rating.value), func.count(Rating.id))
            .outerjoin(Rating, Rating.trail_id == Trail.id)
            .filter(Trail.author_id == author_id)
            .group_by(Trail.id)
            .order_by(Trail.created_at.desc(), Trail.id.desc())
            .all()
        )
        trails = []
        for trail, average, count in rows:
            item = trail.to_summary_dict()
            item["avg_rating"] = round(float(average), 2) if average is not None else None
            item["ratings_count"] = count
            trails.append(item)
        return trails
