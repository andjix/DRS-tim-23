"""Logic of the logged-in user's profile."""

from typing import Any, Dict, Optional

from sqlalchemy.exc import IntegrityError

from app.errors import ApiError
from app.extensions import db
from app.models.user import User
from app.services.upload_service import UploadService

EMAIL_TAKEN = "Email je već zauzet"


class UserService:
    """Editing the profile data and the profile image."""

    def __init__(self, upload_service: UploadService) -> None:
        """Receives the upload service, which checks and deletes images."""
        self.upload_service = upload_service

    def update_me(self, user: User, data: Dict[str, Any]) -> User:
        """Saves the new profile data (data is already validated)."""
        other = User.query.filter(User.email == data["email"], User.id != user.id).first()
        if other is not None:
            raise ApiError(EMAIL_TAKEN, 409, details={"email": EMAIL_TAKEN})

        for name, value in data.items():
            setattr(user, name, value)
        try:
            db.session.commit()
        except IntegrityError:
            # Someone took the same email at the same moment (unique index).
            db.session.rollback()
            raise ApiError(EMAIL_TAKEN, 409, details={"email": EMAIL_TAKEN})
        return user

    def set_profile_image(self, user: User, path: Optional[str]) -> User:
        """Sets the profile image (None removes it) and deletes the old file."""
        if path is not None and not (isinstance(path, str) and self.upload_service.image_exists(path)):
            raise ApiError("Slika ne postoji", 400, details={"image_path": "Slika ne postoji"})

        old_path = user.profile_image_path
        user.profile_image_path = path
        db.session.commit()
        if old_path != path:
            self.upload_service.delete_upload(old_path)
        return user
