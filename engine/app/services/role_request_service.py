"""Role request logic: a hiker asks for the author role, the admin approves or rejects.

The service does not know about HTTP (no Flask request here); it raises ApiError
and the error handler turns it into a JSON response.
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import joinedload

from app.errors import ApiError
from app.extensions import db
from app.models.notification import TYPE_ROLE_REQUEST_DECIDED
from app.models.role_request import (
    STATUS_APPROVED,
    STATUS_PENDING,
    STATUS_REJECTED,
    RoleRequest,
)
from app.models.user import ROLE_ADMIN, ROLE_AUTHOR, User
from app.services.email_queue import enqueue_email
from app.services.notification_service import notify_users
from app.websocket.events import publish_to_role, publish_to_users

DECISION_TITLE = "Odluka o zahtevu za ulogu autora"


class RoleRequestService:
    """Creating, listing and deciding requests for the author role (with real-time events)."""

    def create_request(self, user: User) -> RoleRequest:
        """Saves a new pending request; 409 if the user already has one."""
        # The user's row is locked until the commit, so a double click cannot make two requests.
        db.session.query(User.id).filter_by(id=user.id).with_for_update().one()
        pending = (
            RoleRequest.query.filter_by(user_id=user.id, status=STATUS_PENDING)
            .with_for_update()
            .first()
        )
        if pending is not None:
            raise ApiError("Već imate zahtev koji čeka odluku", 409)

        role_request = RoleRequest(user_id=user.id, status=STATUS_PENDING)
        db.session.add(role_request)
        db.session.commit()
        # After the commit, so the admin never sees a request that was not saved.
        publish_to_role(ROLE_ADMIN, "role_request_created", role_request.to_admin_dict())
        return role_request

    def my_latest(self, user: User) -> Optional[RoleRequest]:
        """Returns the last request of the user (None if the user never sent one)."""
        return (
            RoleRequest.query.filter_by(user_id=user.id)
            .order_by(RoleRequest.id.desc())
            .first()
        )

    def list_requests(self, status: Optional[str] = None) -> List[RoleRequest]:
        """Requests for the admin, the newest first; users are loaded in the same query."""
        query = RoleRequest.query.options(joinedload(RoleRequest.user))
        if status is not None:
            query = query.filter_by(status=status)
        return query.order_by(RoleRequest.id.desc()).all()

    def approve(self, request_id: int, admin: User) -> RoleRequest:
        """Approves the request and gives the user the author role (one transaction)."""
        role_request = self._get_pending(request_id)
        role_request.user.role = ROLE_AUTHOR
        return self._decide(role_request, admin, STATUS_APPROVED)

    def reject(self, request_id: int, admin: User, reason: str) -> RoleRequest:
        """Rejects the request; the reason is already validated."""
        role_request = self._get_pending(request_id)
        role_request.rejection_reason = reason
        return self._decide(role_request, admin, STATUS_REJECTED)

    @staticmethod
    def _get_pending(request_id: int) -> RoleRequest:
        """Finds and locks the request: 404 if it does not exist, 409 if it is already decided."""
        # The lock makes a second admin wait, and then see that the decision was already made.
        role_request = db.session.get(RoleRequest, request_id, with_for_update=True)
        if role_request is None:
            raise ApiError("Zahtev ne postoji", 404)
        if role_request.status != STATUS_PENDING:
            raise ApiError("O ovom zahtevu je već odlučeno", 409)
        return role_request

    @staticmethod
    def _decide(role_request: RoleRequest, admin: User, status: str) -> RoleRequest:
        """Saves the decision, who made it and when."""
        role_request.status = status
        role_request.decided_by = admin.id
        role_request.decided_at = datetime.utcnow()
        db.session.commit()
        # Only puts the email in the queue; the worker process sends it.
        enqueue_email(
            role_request.user.email,
            DECISION_TITLE,
            RoleRequestService._decision_email_body(role_request),
        )
        # Saved in the database, so the user sees the decision also at the next login.
        notify_users(
            [role_request.user_id],
            TYPE_ROLE_REQUEST_DECIDED,
            DECISION_TITLE,
            RoleRequestService._decision_text(role_request),
        )
        # Last, because the client then loads the saved notification.
        publish_to_users([role_request.user_id], "role_request_decided", role_request.to_dict())
        return role_request

    @staticmethod
    def _decision_text(role_request: RoleRequest) -> str:
        """The decision in one or two sentences (email and notification)."""
        if role_request.status == STATUS_APPROVED:
            return "Vaš zahtev je odobren. Sada ste autor i možete da objavljujete staze."
        return (
            "Vaš zahtev za ulogu autora je odbijen.\n"
            f"Razlog: {role_request.rejection_reason}"
        )

    @staticmethod
    def _decision_email_body(role_request: RoleRequest) -> str:
        """Text of the email about the decision; a rejection contains the reason."""
        decision = RoleRequestService._decision_text(role_request)
        return f"Zdravo {role_request.user.first_name},\n\n{decision}\n\nPlaninarske staze"
