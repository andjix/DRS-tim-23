"""Old test notifications, so the bell is not empty after `flask seed` (new ones are sent live)."""

from datetime import datetime, timedelta
from typing import Dict

from app.extensions import db
from app.models.notification import (
    TYPE_ROLE_REQUEST_DECIDED,
    TYPE_STORM_WARNING,
    Notification,
)
from app.models.trail import Trail
from app.models.user import User
from app.seed.role_requests import REJECTION_REASON


def seed_notifications(users: Dict[str, User], trails: Dict[str, Trail]) -> int:
    """Saves the notifications without sending them live; returns how many were made."""
    now = datetime.utcnow()
    midzor = trails["midzor"]
    storm = {
        "type": TYPE_STORM_WARNING,
        "title": f"Najavljeno nevreme: {midzor.name}",
        "message": "U naredna 24 sata se očekuje grmljavina.",
        "trail_id": midzor.id,
        "created_at": now - timedelta(days=3),
    }
    notifications = [
        # The same decision as in seed/role_requests.py.
        Notification(
            user_id=users["milica@staze.test"].id,
            type=TYPE_ROLE_REQUEST_DECIDED,
            title="Odluka o zahtevu za ulogu autora",
            message=f"Vaš zahtev za ulogu autora je odbijen.\nRazlog: {REJECTION_REASON}",
            created_at=now - timedelta(days=4),
        ),
        Notification(user_id=users["ana@staze.test"].id, is_read=True, **storm),
        Notification(user_id=users["petar@staze.test"].id, **storm),
    ]
    db.session.add_all(notifications)
    db.session.commit()
    return len(notifications)
