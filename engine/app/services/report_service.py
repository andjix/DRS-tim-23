"""Data for the administrator's report: the top authors (cached)."""

from typing import Any, Dict, List, Tuple

from sqlalchemy import func

from app.cache import keys
from app.cache.trail_cache import get_cached_list
from app.extensions import db
from app.models.rating import Rating
from app.models.trail import Trail
from app.models.user import User

TOP_AUTHORS_LIMIT = 5


class ReportService:
    """Statistics about the whole platform."""

    def __init__(self, top_authors_cache_seconds: int) -> None:
        """Receives how long the top authors stay in the cache."""
        self.top_authors_cache_seconds = top_authors_cache_seconds

    def top_authors(self) -> Tuple[List[Dict[str, Any]], bool]:
        """Five best authors by average rating; the second value tells if they are from the cache."""
        return get_cached_list(
            keys.TOP_AUTHORS, self.top_authors_cache_seconds, self._load_top_authors
        )

    @staticmethod
    def _load_top_authors() -> List[Dict[str, Any]]:
        """Reads the authors from the database, with one SQL query.

        The average is taken over all ratings of all trails of the author. Authors
        without ratings are left out (inner join). With the same average, the author
        with more ratings is first.
        """
        average = func.avg(Rating.value)
        count = func.count(Rating.id)
        rows = (
            db.session.query(User.id, User.first_name, User.last_name, average, count)
            .join(Trail, Trail.author_id == User.id)
            .join(Rating, Rating.trail_id == Trail.id)
            .group_by(User.id, User.first_name, User.last_name)
            .order_by(average.desc(), count.desc(), User.id)
            .limit(TOP_AUTHORS_LIMIT)
            .all()
        )
        return [
            {
                "id": user_id,
                "first_name": first_name,
                "last_name": last_name,
                "avg_rating": round(float(avg_rating), 2),
                "ratings_count": ratings_count,
            }
            for user_id, first_name, last_name, avg_rating, ratings_count in rows
        ]
