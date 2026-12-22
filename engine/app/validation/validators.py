"""Shared input checks (same rules as on the client, PLAN_RADA.md chapter 2.11).

Every clean_* helper reads one field from the request data, adds a message to
`errors` if the value is not valid and returns the cleaned value (or None).
A validate_* function collects all messages and raises one ApiError(400) with
"details", so the user sees every problem in the form at once.
"""

import re
from datetime import date, datetime
from typing import Any, Dict, Iterable, Optional

from app.errors import ApiError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
EMAIL_MAX_LENGTH = 120
PASSWORD_MIN_LENGTH = 8
MIN_AGE_YEARS = 13
GENDERS = ("male", "female")

REQUIRED = "Polje je obavezno"


def raise_if_errors(errors: Dict[str, str]) -> None:
    """Raises a validation error (400) if any field has a problem."""
    if errors:
        raise ApiError("Podaci nisu ispravni", 400, details=errors)


def clean_text(
    data: Dict[str, Any],
    field: str,
    errors: Dict[str, str],
    max_length: int,
    required: bool = True,
) -> Optional[str]:
    """Returns stripped text; empty optional text becomes None."""
    value = data.get(field)
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            errors[field] = REQUIRED
        return None
    if not isinstance(value, str):
        errors[field] = "Vrednost mora biti tekst"
        return None
    value = value.strip()
    if len(value) > max_length:
        errors[field] = f"Najviše {max_length} karaktera"
        return None
    return value


def clean_number(
    data: Dict[str, Any],
    field: str,
    errors: Dict[str, str],
    min_value: float,
    max_value: float,
    required: bool = True,
    integer: bool = False,
) -> Optional[float]:
    """Returns a number in [min_value, max_value]; integer=True accepts only whole numbers."""
    value = data.get(field)
    if value is None or value == "":
        if required:
            errors[field] = REQUIRED
        return None
    # bool is a subclass of int in Python, so True must not pass as 1.
    if isinstance(value, bool):
        errors[field] = "Vrednost mora biti broj"
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        errors[field] = "Vrednost mora biti broj"
        return None
    if integer and not number.is_integer():
        errors[field] = "Vrednost mora biti ceo broj"
        return None
    if not min_value <= number <= max_value:
        errors[field] = f"Vrednost mora biti između {min_value:g} i {max_value:g}"
        return None
    return int(number) if integer else number


def clean_date(
    data: Dict[str, Any],
    field: str,
    errors: Dict[str, str],
    required: bool = True,
    allow_future: bool = False,
) -> Optional[date]:
    """Returns a date from the "YYYY-MM-DD" format; by default it must not be in the future."""
    value = data.get(field)
    if value is None or value == "":
        if required:
            errors[field] = REQUIRED
        return None
    try:
        parsed = datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        errors[field] = "Datum mora biti u formatu GGGG-MM-DD"
        return None
    if not allow_future and parsed > date.today():
        errors[field] = "Datum ne sme biti u budućnosti"
        return None
    return parsed


def clean_choice(
    data: Dict[str, Any],
    field: str,
    errors: Dict[str, str],
    choices: Iterable[str],
    required: bool = True,
) -> Optional[str]:
    """Returns the value if it is one of the allowed choices."""
    value = data.get(field)
    if value is None or value == "":
        if required:
            errors[field] = REQUIRED
        return None
    allowed = list(choices)
    if value not in allowed:
        errors[field] = "Dozvoljene vrednosti: {}".format(", ".join(allowed))
        return None
    return value


def clean_bool(data: Dict[str, Any], field: str, errors: Dict[str, str], default: bool = False) -> bool:
    """Returns a boolean flag (missing field means the default)."""
    value = data.get(field, default)
    if not isinstance(value, bool):
        errors[field] = "Vrednost mora biti true ili false"
        return default
    return value


def clean_email(data: Dict[str, Any], field: str, errors: Dict[str, str]) -> Optional[str]:
    """Returns the email in lower case, so the same address is always the same key."""
    value = clean_text(data, field, errors, EMAIL_MAX_LENGTH)
    if value is None:
        return None
    if not EMAIL_PATTERN.match(value):
        errors[field] = "Email nije ispravan"
        return None
    return value.lower()


def clean_password(data: Dict[str, Any], field: str, errors: Dict[str, str]) -> Optional[str]:
    """Checks the password rules: at least 8 characters, a letter and a digit (not stripped)."""
    value = data.get(field)
    if not isinstance(value, str) or not value:
        errors[field] = REQUIRED
        return None
    if len(value) < PASSWORD_MIN_LENGTH:
        errors[field] = f"Lozinka mora imati bar {PASSWORD_MIN_LENGTH} karaktera"
        return None
    if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        errors[field] = "Lozinka mora imati bar jedno slovo i jedan broj"
        return None
    return value


def _years_between(start: date, end: date) -> int:
    """Returns the number of full years between two dates."""
    years = end.year - start.year
    if (end.month, end.day) < (start.month, start.day):
        years -= 1
    return years


def clean_birth_date(data: Dict[str, Any], field: str, errors: Dict[str, str]) -> Optional[date]:
    """Birth date is in the past and the user is at least 13 years old."""
    value = clean_date(data, field, errors)
    if value is not None and _years_between(value, date.today()) < MIN_AGE_YEARS:
        errors[field] = f"Morate imati bar {MIN_AGE_YEARS} godina"
        return None
    return value


def validate_profile_fields(data: Dict[str, Any], errors: Dict[str, str]) -> Dict[str, Any]:
    """Checks the profile fields (shared by registration and profile edit)."""
    return {
        "first_name": clean_text(data, "first_name", errors, 50),
        "last_name": clean_text(data, "last_name", errors, 50),
        "birth_date": clean_birth_date(data, "birth_date", errors),
        "gender": clean_choice(data, "gender", errors, GENDERS),
        "country": clean_text(data, "country", errors, 60),
        "street": clean_text(data, "street", errors, 100),
        "street_number": clean_text(data, "street_number", errors, 10),
    }


def validate_registration(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validates the registration form and returns cleaned data."""
    errors: Dict[str, str] = {}
    cleaned = validate_profile_fields(data, errors)
    cleaned["email"] = clean_email(data, "email", errors)
    cleaned["password"] = clean_password(data, "password", errors)
    raise_if_errors(errors)
    return cleaned


def validate_login(data: Dict[str, Any]) -> Dict[str, str]:
    """Login only checks that both fields are sent (rules are checked at registration)."""
    errors: Dict[str, str] = {}
    email = clean_text(data, "email", errors, EMAIL_MAX_LENGTH)
    password = data.get("password")
    if not isinstance(password, str) or not password:
        errors["password"] = REQUIRED
    raise_if_errors(errors)
    return {"email": email.lower(), "password": password}

def validate_profile(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validates the profile edit: the registration fields without the password."""
    errors: Dict[str, str] = {}
    cleaned = validate_profile_fields(data, errors)
    cleaned["email"] = clean_email(data, "email", errors)
    raise_if_errors(errors)
    return cleaned