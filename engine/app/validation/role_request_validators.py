"""Input checks for role requests (uses the shared clean_* helpers)."""

from typing import Any, Dict, Optional

from app.errors import ApiError
from app.models.role_request import REQUEST_STATUSES
from app.validation.validators import clean_text, raise_if_errors

REASON_MIN_LENGTH = 5
REASON_MAX_LENGTH = 500


def validate_rejection(data: Dict[str, Any]) -> str:
    """Returns the rejection reason; it is required, so the user knows why."""
    errors: Dict[str, str] = {}
    reason = clean_text(data, "reason", errors, REASON_MAX_LENGTH)
    if reason is not None and len(reason) < REASON_MIN_LENGTH:
        errors["reason"] = f"Razlog mora imati bar {REASON_MIN_LENGTH} karaktera"
    raise_if_errors(errors)
    return reason


def validate_status_filter(status: Optional[str]) -> Optional[str]:
    """Returns the status from the query string; None (no filter) means all requests."""
    if not status:
        return None
    if status not in REQUEST_STATUSES:
        raise ApiError("Nepoznat status zahteva", 400)
    return status
