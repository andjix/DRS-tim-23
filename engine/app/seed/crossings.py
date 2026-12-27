"""
The two Kopaonik trails have the most crossings, so that range is the most visited one.
Authors log crossings too (highest peak on the author profile).
"""

from datetime import date
from typing import Dict, List, Tuple

from app.extensions import db
from app.models.crossing import Crossing
from app.models.follow import Follow
from app.models.trail import Trail
from app.models.user import User

MARKO = "marko.autor@staze.test"
JELENA = "jelena.autor@staze.test"
NIKOLA = "nikola.autor@staze.test"
ANA = "ana@staze.test"
PETAR = "petar@staze.test"
MILICA = "milica@staze.test"
STEFAN = "stefan@staze.test"

# (trail key, user email, date, duration in minutes, distance in km, weather)
_CROSSINGS: List[Tuple[str, str, date, int, float, str]] = [
    ("pancic_brzece", ANA, date(2026, 7, 4), 495, 16.2, "sunny"),
    ("pancic_brzece", PETAR, date(2026, 7, 11), 450, 16.0, "cloudy"),
    ("pancic_brzece", MARKO, date(2026, 8, 2), 390, 16.0, "sunny"),
    ("pancic_brzece", MILICA, date(2026, 9, 5), 520, 15.8, "fog"),
    ("pancic_brzece", NIKOLA, date(2026, 9, 19), 410, 16.1, "sunny"),
    ("pancic_rudiste", STEFAN, date(2026, 6, 14), 165, 6.1, "sunny"),
    ("pancic_rudiste", ANA, date(2026, 8, 23), 150, 6.0, "cloudy"),
    ("pancic_rudiste", MARKO, date(2026, 10, 3), 120, 6.0, "rain"),
    ("pancic_rudiste", PETAR, date(2026, 11, 28), 190, 6.2, "snow"),
    ("midzor", MARKO, date(2026, 6, 20), 380, 14.5, "sunny"),
    ("midzor", JELENA, date(2026, 7, 18), 405, 14.6, "cloudy"),
    ("midzor", ANA, date(2026, 8, 8), 460, 14.5, "sunny"),
    ("midzor", PETAR, date(2026, 9, 12), 430, 14.4, "fog"),
    ("tornik", STEFAN, date(2026, 5, 9), 225, 9.0, "rain"),
    ("tornik", MILICA, date(2026, 6, 6), 210, 9.2, "sunny"),
    ("tornik", NIKOLA, date(2026, 10, 24), 180, 9.0, "cloudy"),
    ("zboriste", JELENA, date(2026, 7, 25), 270, 12.0, "sunny"),
    ("zboriste", MILICA, date(2026, 8, 15), 320, 12.3, "cloudy"),
    ("siljak", PETAR, date(2026, 9, 26), 260, 8.5, "sunny"),
    ("siljak", NIKOLA, date(2026, 10, 10), 240, 8.6, "cloudy"),
]

# (user email, trail key): every hiker follows two trails.
_FOLLOWS: List[Tuple[str, str]] = [
    (ANA, "midzor"), (ANA, "pancic_brzece"),
    (PETAR, "midzor"), (PETAR, "siljak"),
    (MILICA, "tornik"), (MILICA, "zboriste"),
    (STEFAN, "pancic_brzece"), (STEFAN, "pancic_rudiste"),
]


def seed_crossings(users: Dict[str, User], trails: Dict[str, Trail]) -> Dict[str, int]:
    """Creates crossings and follows; returns how many of each were made."""
    for key, email, crossed_on, minutes, distance, weather in _CROSSINGS:
        db.session.add(Crossing(
            trail_id=trails[key].id,
            user_id=users[email].id,
            crossed_on=crossed_on,
            duration_minutes=minutes,
            distance_km=distance,
            weather=weather,
        ))
    for email, key in _FOLLOWS:
        db.session.add(Follow(user_id=users[email].id, trail_id=trails[key].id))
    db.session.commit()
    return {"crossings": len(_CROSSINGS), "follows": len(_FOLLOWS)}
