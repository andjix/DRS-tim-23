"""Test requests for the author role: two are pending, one is rejected."""

from datetime import datetime, timedelta
from typing import Dict

from app.extensions import db
from app.models.role_request import STATUS_PENDING, STATUS_REJECTED, RoleRequest
from app.models.user import User

REJECTION_REASON = "Profil nema sliku. Dodajte sliku profila i pošaljite zahtev ponovo."


def seed_role_requests(users: Dict[str, User]) -> int:
    """Creates the requests and returns how many were made."""
    now = datetime.utcnow()
    role_requests = [
        RoleRequest(
            user_id=users["milica@staze.test"].id,
            status=STATUS_REJECTED,
            rejection_reason=REJECTION_REASON,
            created_at=now - timedelta(days=5),
            decided_at=now - timedelta(days=4),
            decided_by=users["admin@staze.test"].id,
        ),
        RoleRequest(
            user_id=users["ana@staze.test"].id,
            status=STATUS_PENDING,
            created_at=now - timedelta(days=2),
        ),
        RoleRequest(
            user_id=users["petar@staze.test"].id,
            status=STATUS_PENDING,
            created_at=now - timedelta(days=1),
        ),
    ]
    db.session.add_all(role_requests)
    db.session.commit()
    return len(role_requests)
