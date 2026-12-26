"""Following a trail: follow, unfollow and lists of followers."""

from typing import Any, Dict, List

from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.follow import Follow
from app.models.trail import Trail
from app.models.user import User
from app.services.trail_service import TrailService


class FollowService:
    """Follow and unfollow are idempotent: doing them twice is not an error."""

    def __init__(self, trail_service: TrailService) -> None:
        """Receives the trail service, which finds the trail or raises 404."""
        self.trail_service = trail_service

    def follow(self, user: User, trail_id: int) -> Dict[str, Any]:
        """Starts following the trail."""
        trail = self.trail_service.get_trail(trail_id)
        if db.session.get(Follow, (user.id, trail.id)) is None:
            db.session.add(Follow(user_id=user.id, trail_id=trail.id))
            try:
                db.session.commit()
            except IntegrityError:
                # A parallel request added it first; the result is the same.
                db.session.rollback()
        return self.state(user, trail.id)

    def unfollow(self, user: User, trail_id: int) -> Dict[str, Any]:
        """Stops following the trail."""
        trail = self.trail_service.get_trail(trail_id)
        follow = db.session.get(Follow, (user.id, trail.id))
        if follow is not None:
            db.session.delete(follow)
            db.session.commit()
        return self.state(user, trail.id)

    def state(self, user: User, trail_id: int) -> Dict[str, Any]:
        """{following, followers} of one trail for the logged-in user."""
        trail = self.trail_service.get_trail(trail_id)
        followers = self.followers_of(trail.id)
        return {"following": user.id in followers, "followers": len(followers)}

    @staticmethod
    def followers_of(trail_id: int) -> List[int]:
        """Ids of the users who follow the trail (for notifications)."""
        return [follow.user_id for follow in Follow.query.filter_by(trail_id=trail_id)]

    @staticmethod
    def trails_with_followers() -> List[Trail]:
        """Trails with at least one follower (for the storm check)."""
        return Trail.query.filter(Trail.id.in_(db.select(Follow.trail_id))).all()
