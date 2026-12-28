"""Admin logic: list all users and delete an account."""

from typing import Any, Dict, List, Optional

from sqlalchemy import or_

from app.cache.trail_cache import invalidate_trail_lists
from app.errors import ApiError
from app.extensions import db
from app.models.comment import Comment
from app.models.trail import Trail
from app.models.user import ROLE_ADMIN, ROLES, User
from app.models.crossing import Crossing
from app.models.user import ROLE_AUTHOR, ROLE_HIKER
from app.services.upload_service import UploadService

USERS_PER_PAGE = 20


class AdminService:
    """Operations that only the administrator may do with users."""

    def __init__(self, upload_service: UploadService) -> None:
        """Receives the upload service, which deletes images from the disk."""
        self.upload_service = upload_service
        
    @staticmethod
    def stats() -> Dict[str, int]:
        """Numbers for the admin dashboard."""
        hikers = User.query.filter_by(role=ROLE_HIKER).count()
        authors = User.query.filter_by(role=ROLE_AUTHOR).count()
        return {
            "users": hikers + authors,
            "hikers": hikers,
            "authors": authors,
            "trails": Trail.query.count(),
            "crossings": Crossing.query.count(),
        }
    
    def list_users(self, search: str, role: str, page: int) -> Dict[str, Any]:
        """One page of users, filtered by name or email and by role."""
        query = db.select(User).order_by(User.last_name, User.first_name, User.id)
        if search:
            full_name = User.first_name + " " + User.last_name
            query = query.where(or_(
                full_name.contains(search, autoescape=True),
                User.email.contains(search, autoescape=True),
            ))
        if role in ROLES:
            query = query.where(User.role == role)
        pagination = db.paginate(query, page=page, per_page=USERS_PER_PAGE, error_out=False)
        return {
            "items": [user.to_dict() for user in pagination.items],
            "page": pagination.page,
            "pages": pagination.pages,
            "total": pagination.total,
        }

    def delete_user(self, admin: User, user_id: int) -> None:
        """Deletes the account; the database removes its trails, comments, ratings and favorites."""
        user = db.session.get(User, user_id)
        if user is None:
            raise ApiError("Korisnik ne postoji", 404)
        if user.id == admin.id or user.role == ROLE_ADMIN:
            raise ApiError("Administratorski nalog ne može da se obriše", 403)

        # Image names are collected before the rows are gone.
        images = self._image_paths(user)
        db.session.delete(user)
        db.session.commit()
        # The user's trails and ratings are gone too.
        invalidate_trail_lists()
        for path in images:
            self.upload_service.delete_upload(path)

    @staticmethod
    def _image_paths(user: User) -> List[Optional[str]]:
        """Images of the user, of the user's trails and of the comments that will be deleted."""
        trails = Trail.query.filter_by(author_id=user.id).all()
        comments = (
            Comment.query.join(Trail, Comment.trail_id == Trail.id)
            .filter(or_(Comment.user_id == user.id, Trail.author_id == user.id))
            .all()
        )
        paths = [user.profile_image_path]
        paths.extend(trail.image_path for trail in trails)
        paths.extend(comment.image_path for comment in comments)
        crossings = (
            Crossing.query.join(Trail, Crossing.trail_id == Trail.id)
            .filter(or_(Crossing.user_id == user.id, Trail.author_id == user.id))
            .all()
        )
        paths.extend(crossing.image_path for crossing in crossings)
        return paths
