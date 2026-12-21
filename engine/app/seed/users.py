"""Test users (all passwords: Planina123)."""

from datetime import date
from typing import Dict

from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models.user import ROLE_ADMIN, ROLE_AUTHOR, ROLE_HIKER, User

SEED_PASSWORD = "Planina123"

# email, first name, last name, role, gender, birth date
_USERS = [
    ("admin@staze.test", "Admin", "Adminović", ROLE_ADMIN, "other", date(1990, 1, 1)),
    ("marko.autor@staze.test", "Marko", "Marković", ROLE_AUTHOR, "male", date(1988, 5, 14)),
    ("jelena.autor@staze.test", "Jelena", "Jovanović", ROLE_AUTHOR, "female", date(1992, 9, 3)),
    ("nikola.autor@staze.test", "Nikola", "Nikolić", ROLE_AUTHOR, "male", date(1985, 11, 22)),
    ("ana@staze.test", "Ana", "Anić", ROLE_HIKER, "female", date(1999, 2, 8)),
    ("petar@staze.test", "Petar", "Petrović", ROLE_HIKER, "male", date(2001, 7, 19)),
    ("milica@staze.test", "Milica", "Milić", ROLE_HIKER, "female", date(1997, 4, 30)),
    ("stefan@staze.test", "Stefan", "Stefanović", ROLE_HIKER, "male", date(2003, 12, 1)),
]


def seed_users() -> Dict[str, User]:
    """Creates the test users and returns them by email (other seed functions need them)."""
    # One hash for everyone: hashing is slow on purpose, and the password is the same.
    password_hash = generate_password_hash(SEED_PASSWORD)
    users: Dict[str, User] = {}
    for email, first_name, last_name, role, gender, birth_date in _USERS:
        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password_hash=password_hash,
            birth_date=birth_date,
            gender=gender,
            country="Srbija",
            street="Bulevar oslobođenja",
            street_number="10",
            role=role,
        )
        db.session.add(user)
        users[email] = user
    db.session.commit()
    return users
