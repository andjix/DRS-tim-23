"""Comment logic: any logged-in user (author or hiker) leaves a comment on a trail."""

from typing import Any, Dict, List

from app.extensions import db
from app.models.comment import Comment
from app.models.user import User
from app.services.trail_service import TrailService


class CommentService:
    """Creating and listing comments of a trail."""

    def __init__(self, trail_service: TrailService) -> None:
        """Receives the trail service, which finds the trail or raises 404."""
        self.trail_service = trail_service

    def create(self, user: User, trail_id: int, data: Dict[str, Any]) -> Comment:
        """Saves a new comment (data is already validated)."""
        trail = self.trail_service.get_trail(trail_id)
        comment = Comment(
            trail_id=trail.id,
            user_id=user.id,
            title=data["title"],
            text=data["text"],
            image_path=data["image_path"],
        )
        db.session.add(comment)
        db.session.commit()

        # TODO [P] (Jeftić, email_queue): if user.id != trail.author_id, call
        # enqueue_email(trail.author.email, subject, body) with the commenter's name,
        # the trail name and the comment text, so the author gets an email.
        return comment

    def list_for_trail(self, trail_id: int) -> List[Dict[str, Any]]:
        """Comments of the trail, the newest first."""
        trail = self.trail_service.get_trail(trail_id)
        comments = (
            Comment.query.filter_by(trail_id=trail.id)
            .order_by(Comment.created_at.desc(), Comment.id.desc())
            .all()
        )
        return [comment.to_dict() for comment in comments]
