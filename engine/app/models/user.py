"""User model (table users)."""

from datetime import datetime
from typing import Any, Dict, Optional

from app.extensions import db

ROLE_HIKER = "hiker"
ROLE_AUTHOR = "author"
ROLE_ADMIN = "admin"
ROLES = (ROLE_HIKER, ROLE_AUTHOR, ROLE_ADMIN)


class User(db.Model):
    """Registered user. A new user is always a hiker (reader)."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    country = db.Column(db.String(60), nullable=False)
    street = db.Column(db.String(100), nullable=False)
    street_number = db.Column(db.String(10), nullable=False)
    role = db.Column(db.String(10), nullable=False, default=ROLE_HIKER)
    profile_image_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    @property
    def full_name(self) -> str:
        """First and last name, e.g. for emails and notifications."""
        return f"{self.first_name} {self.last_name}"

    def _image_url(self) -> Optional[str]:
        """Public URL of the profile image (or None)."""
        if not self.profile_image_path:
            return None
        return f"/api/uploads/{self.profile_image_path}"

    def to_dict(self) -> Dict[str, Any]:
        """All data except the password hash (my profile, admin table)."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "birth_date": self.birth_date.isoformat(),
            "gender": self.gender,
            "country": self.country,
            "street": self.street,
            "street_number": self.street_number,
            "role": self.role,
            "image_url": self._image_url(),
            "created_at": self.created_at.isoformat(),
        }

    def to_public_dict(self) -> Dict[str, Any]:
        """Data other users may see (author profile, lists)."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "role": self.role,
            "image_url": self._image_url(),
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        """Short text for debugging."""
        return f"<User {self.id} {self.email} {self.role}>"
