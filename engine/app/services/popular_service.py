"""The most popular trails: ranked by average rating and cached in Redis."""

from typing import Any, Dict, List, Tuple

from sqlalchemy import func

from app.cache import keys
from app.cache.trail_cache import get_cached_list
from app.extensions import db
from app.models.favorite import Favorite
from app.models.rating import Rating
from app.models.trail import Trail


class PopularService:
    """List of the most popular trails for the top of the trails page."""

    def __init__(self, cache_seconds: int, limit: int) -> None:
        """Receives how long the list stays in the cache and how many trails it has."""
        self.cache_seconds = cache_seconds
        self.limit = limit

    def popular_trails(self) -> Tuple[List[Dict[str, Any]], bool]:
        """The most popular trails; the second value tells if they are from the cache."""
        return get_cached_list(keys.POPULAR_TRAILS, self.cache_seconds, self._load_popular_trails)

    def _load_popular_trails(self) -> List[Dict[str, Any]]:
        """Reads the ranked trails from the database, with one SQL query.

        Trails without ratings are left out (inner join). With the same average rating,
        the trail with more favorites is first, then the newer one.
        """
        average = func.avg(Rating.value)
        ratings_count = func.count(Rating.id)
        # Favorites are counted in a subquery: joining both tables directly would repeat
        # every rating once per favorite, so the number of ratings would be wrong.
        favorites = (
            db.session.query(
                Favorite.trail_id, func.count(Favorite.user_id).label("favorites_count")
            )
            .group_by(Favorite.trail_id)
            .subquery()
        )
        # A trail without favorites has no row in the subquery, so it counts as 0.
        favorites_count = func.coalesce(favorites.c.favorites_count, 0)
        rows = (
            db.session.query(Trail, average, ratings_count, favorites_count)
            .join(Rating, Rating.trail_id == Trail.id)
            .outerjoin(favorites, favorites.c.trail_id == Trail.id)
            .group_by(Trail.id, favorites.c.favorites_count)
            .order_by(average.desc(), favorites_count.desc(), Trail.created_at.desc(), Trail.id.desc())
            .limit(self.limit)
            .all()
        )
        items = []
        for trail, avg_rating, ratings, favorites_number in rows:
            item = trail.to_summary_dict()
            item["avg_rating"] = round(float(avg_rating), 2)
            item["ratings_count"] = ratings
            item["favorites_count"] = favorites_number
            items.append(item)
        return items
