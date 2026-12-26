"""Trail logic: create, edit, delete (only the author of the trail), list and detail.

The service does not know about HTTP (no Flask request here); it raises ApiError
and the error handler turns it into a JSON response.
"""

from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func

from app.cache.trail_cache import invalidate_trail_lists
from app.errors import ApiError
from app.extensions import db
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.rating import Rating
from app.models.trail import Trail, TrailStep
from app.models.user import User
from app.models.crossing import Crossing
from app.services.upload_service import UploadService
from app.services.weather_service import invalidate_weather

TRAILS_PER_PAGE = 12


class TrailService:
    """Trail CRUD. Only the user who published a trail may edit or delete it (not even the admin)."""

    def __init__(self, upload_service: Optional[UploadService] = None) -> None:
        """The upload service is needed only for update and delete (they remove old images)."""
        self.upload_service = upload_service

    def create(self, author: User, data: Dict[str, Any]) -> Trail:
        """Creates a new trail with its steps (data is already validated)."""
        fields = dict(data)
        steps = fields.pop("steps")
        trail = Trail(author_id=author.id, **fields)
        trail.steps = self._build_steps(steps)
        db.session.add(trail)
        db.session.commit()
        invalidate_trail_lists()
        return trail

    def update(self, user: User, trail_id: int, data: Dict[str, Any]) -> Trail:
        """Replaces all trail data and steps; 403 if the user is not the author of the trail."""
        trail = self.get_trail(trail_id)
        self._check_owner(trail, user)

        fields = dict(data)
        steps = fields.pop("steps")
        coordinates_changed = self._coordinates_changed(trail, fields["peak_lat"], fields["peak_lon"])
        old_lat, old_lon = float(trail.peak_lat), float(trail.peak_lon)
        old_image = trail.image_path 

        for name, value in fields.items():
            setattr(trail, name, value)
        # Old steps are removed from the list, so "delete-orphan" deletes them from the database.
        trail.steps = self._build_steps(steps)
        db.session.commit()
        invalidate_trail_lists()
        self._delete_images([old_image])  

        if coordinates_changed:
            # The only case when the weather cache is deleted by hand (the peak of the trail moved).
            invalidate_weather(old_lat, old_lon)
        return trail

    def delete(self, user: User, trail_id: int) -> None:
        """Deletes the trail; steps, ratings, favorites and comments go with it (ON DELETE CASCADE)."""
        trail = self.get_trail(trail_id)
        self._check_owner(trail, user)
        comments = Comment.query.filter_by(trail_id=trail.id).all()
        images = [trail.image_path] + [comment.image_path for comment in comments]
        images += [crossing.image_path for crossing in Crossing.query.filter_by(trail_id=trail.id)]
        db.session.delete(trail)
        db.session.commit()
        invalidate_trail_lists()
        self._delete_images(images)

    def _delete_images(self, paths: List[Optional[str]]) -> None:
        """Removes images from the disk that nothing uses anymore."""
        if self.upload_service is None:
            return
        for path in paths:
            self.upload_service.delete_upload(path)

    def get_trail(self, trail_id: int) -> Trail:
        """Returns the trail or raises 404."""
        trail = db.session.get(Trail, trail_id)
        if trail is None:
            raise ApiError("Staza ne postoji", 404)
        return trail

    def get_detail(self, trail_id: int, current_user: Optional[User]) -> Dict[str, Any]:
        """All trail data with ratings and favorites; my_rating, is_favorite and is_owner need a login."""
        trail = self.get_trail(trail_id)
        avg_rating, ratings_count = self._rating_stats([trail.id]).get(trail.id, (None, 0))
        favorites_count = Favorite.query.filter_by(trail_id=trail.id).count()

        detail = trail.to_dict()
        detail.update({
            "avg_rating": avg_rating,
            "ratings_count": ratings_count,
            "favorites_count": favorites_count,
            "my_rating": None,
            "is_favorite": False,
            "is_owner": False,
        })
        if current_user is not None:
            my_rating = Rating.query.filter_by(user_id=current_user.id, trail_id=trail.id).first()
            detail["my_rating"] = my_rating.value if my_rating is not None else None
            # Favorite has a composite primary key: (user_id, trail_id).
            detail["is_favorite"] = db.session.get(Favorite, (current_user.id, trail.id)) is not None
            detail["is_owner"] = trail.author_id == current_user.id
        return detail

    def list_trails(self, page: int) -> Dict[str, Any]:
        """One page of trails (newest first), every item with its average rating.

        Filters and search are added later by Rodić (PLAN_RADA.md, 4.4).
        """
        query = db.select(Trail).order_by(Trail.created_at.desc(), Trail.id.desc())
        pagination = db.paginate(query, page=page, per_page=TRAILS_PER_PAGE, error_out=False)

        trails = list(pagination.items)
        stats = self._rating_stats([trail.id for trail in trails])
        items = []
        for trail in trails:
            item = trail.to_summary_dict()
            item["avg_rating"], item["ratings_count"] = stats.get(trail.id, (None, 0))
            items.append(item)

        return {
            "items": items,
            "page": pagination.page,
            "pages": pagination.pages,
            "total": pagination.total,
        }

    @staticmethod
    def _rating_stats(trail_ids: List[int]) -> Dict[int, Tuple[Optional[float], int]]:
        """Average rating and number of ratings per trail, in one SQL query (GROUP BY)."""
        if not trail_ids:
            return {}
        rows = (
            db.session.query(Rating.trail_id, func.avg(Rating.value), func.count(Rating.id))
            .filter(Rating.trail_id.in_(trail_ids))
            .group_by(Rating.trail_id)
            .all()
        )
        return {trail_id: (round(float(average), 2), count) for trail_id, average, count in rows}

    @staticmethod
    def _build_steps(steps: List[Dict[str, str]]) -> List[TrailStep]:
        """Creates step objects; position follows the order in which the author entered them."""
        return [
            TrailStep(position=index + 1, title=step["title"], description=step["description"])
            for index, step in enumerate(steps)
        ]

    @staticmethod
    def _check_owner(trail: Trail, user: User) -> None:
        """Only the user who published the trail may change it (403 for everyone else)."""
        if trail.author_id != user.id:
            raise ApiError("Samo autor staze može da je izmeni ili obriše", 403)

    @staticmethod
    def _coordinates_changed(trail: Trail, new_lat: float, new_lon: float) -> bool:
        """True if the peak coordinates changed (compared with the 6 decimals stored in the database)."""
        return (
            round(float(trail.peak_lat), 6) != round(new_lat, 6)
            or round(float(trail.peak_lon), 6) != round(new_lon, 6)
        )