"""Test trails with route steps, ratings, favorites and comments (PLAN_RADA.md, chapter 5).

Ratings are chosen on purpose: two trails have the same average rating and a
different number of favorites (tie rule of the popular trails list), and one
trail has no rating at all (it does not enter the popular list).
Authors never rate their own trails. Trail images are in app/seed/images.
"""

from typing import Any, Dict, List, Tuple

from app.extensions import db
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.rating import Rating
from app.models.trail import Trail, TrailStep
from app.models.user import User
from app.seed.images import copy_seed_image

MARKO = "marko.autor@staze.test"
JELENA = "jelena.autor@staze.test"
NIKOLA = "nikola.autor@staze.test"
ANA = "ana@staze.test"
PETAR = "petar@staze.test"
MILICA = "milica@staze.test"
STEFAN = "stefan@staze.test"

# Coordinates of the peaks are approximate (PLAN_RADA.md, chapter 5).
# The last Kopaonik trail has the same peak as the first one on purpose (shared weather cache).
_TRAILS: List[Dict[str, Any]] = [
    {
        "key": "midzor",
        "author": MARKO,
        "name": "Stara planina – uspon na Midžor sa Babinog zuba",
        "mountain_range": "Stara planina",
        "trail_type": "summit",
        "length_km": 14.5,
        "elevation_gain_m": 950,
        "highest_point_m": 2169,
        "peak_lat": 43.396,
        "peak_lon": 22.677,
        "season": "kraj proleća, leto i rana jesen",
        "start_time_of_day": "rano ujutru",
        "estimated_duration_min": 420,
        "difficulty": "hard",
        "group_size": "2 do 8 osoba",
        "equipment": "planinarske cipele, štapovi, vetrovka, najmanje 2 l vode",
        "flags": {"is_marked": True, "has_water_source": True, "has_mountain_hut": True},
        "steps": [
            ("Babin zub – Žarkova čuka", "Od planinarskog doma stazom kroz bukovu šumu do prvog proplanka."),
            ("Žarkova čuka – greben", "Blag uspon preko pašnjaka do glavnog grebena Stare planine."),
            ("Greben – Midžor", "Grebenom ka istoku do vrha; vetar je čest, pa je vetrovka obavezna."),
        ],
    },
    {
        "key": "pancic_brzece",
        "author": MARKO,
        "name": "Pančićev vrh iz Brzeća",
        "mountain_range": "Kopaonik",
        "trail_type": "summit",
        "length_km": 16.0,
        "elevation_gain_m": 1100,
        "highest_point_m": 2017,
        "peak_lat": 43.274,
        "peak_lon": 20.826,
        "season": "leto i jesen",
        "start_time_of_day": "ujutru",
        "estimated_duration_min": 480,
        "difficulty": "hard",
        "group_size": "2 do 10 osoba",
        "equipment": "planinarske cipele, kapa, rezervna odeća, užina",
        "flags": {"is_marked": True, "has_water_source": True, "pets_allowed": True},
        "steps": [
            ("Brzeće – Metođe", "Šumskim putem uz potok do proplanka Metođe."),
            ("Metođe – Karaman", "Uspon kroz četinarsku šumu do Karamana."),
            ("Karaman – Pančićev vrh", "Poslednji deo preko otvorenih padina do vrha i mauzoleja."),
        ],
    },
    {
        "key": "tornik",
        "author": MARKO,
        "name": "Tornik – kružna staza",
        "mountain_range": "Zlatibor",
        "trail_type": "circular",
        "length_km": 9.0,
        "elevation_gain_m": 450,
        "highest_point_m": 1496,
        "peak_lat": 43.664,
        "peak_lon": 19.682,
        "season": "cele godine (zimi sa krpljama)",
        "start_time_of_day": "pre podne",
        "estimated_duration_min": 210,
        "difficulty": "easy",
        "group_size": "do 15 osoba",
        "equipment": "udobna obuća, voda",
        "flags": {"is_marked": True, "kid_friendly": True, "pets_allowed": True},
        "steps": [
            ("Ski centar – vrh Tornik", "Uspon pored staze za skijanje do vidikovca na vrhu."),
            ("Vrh – jezero Ribnica", "Silazak blagim šumskim putem ka jezeru."),
        ],
    },
    {
        "key": "zboriste",
        "author": JELENA,
        "name": "Zborište preko Kaluđerskih bara",
        "mountain_range": "Tara",
        "trail_type": "summit",
        "length_km": 12.0,
        "elevation_gain_m": 600,
        "highest_point_m": 1544,
        "peak_lat": 43.881,
        "peak_lon": 19.433,
        "season": "proleće, leto i jesen",
        "start_time_of_day": "ujutru",
        "estimated_duration_min": 300,
        "difficulty": "medium",
        "group_size": "2 do 12 osoba",
        "equipment": "planinarske cipele, voda, zaštita od sunca",
        "flags": {"is_marked": True, "has_water_source": True, "kid_friendly": True},
        "steps": [
            ("Kaluđerske bare – Predov krst", "Šumskim putem kroz četinare do raskrsnice."),
            ("Predov krst – Zborište", "Uspon do vrha sa pogledom na kanjon Drine."),
        ],
    },
    {
        "key": "siljak",
        "author": JELENA,
        "name": "Šiljak na Rtnju",
        "mountain_range": "Rtanj",
        "trail_type": "summit",
        "length_km": 8.5,
        "elevation_gain_m": 900,
        "highest_point_m": 1565,
        "peak_lat": 43.776,
        "peak_lon": 21.893,
        "season": "proleće i jesen (leti je vrelo)",
        "start_time_of_day": "rano ujutru",
        "estimated_duration_min": 270,
        "difficulty": "medium",
        "group_size": "2 do 10 osoba",
        "equipment": "planinarske cipele, najmanje 2 l vode, kapa",
        "flags": {"is_marked": True, "pets_allowed": True},
        "steps": [
            ("Rtanj (selo) – Planinarski put", "Blag uspon kroz šumu i preko livada."),
            ("Strmi deo – kapela na vrhu", "Kamenita, strma staza do vrha Šiljak."),
        ],
    },
    {
        "key": "trem",
        "author": JELENA,
        "name": "Trem – greben Suve planine",
        "mountain_range": "Suva planina",
        "trail_type": "ridge",
        "length_km": 13.0,
        "elevation_gain_m": 1050,
        "highest_point_m": 1810,
        "peak_lat": 43.181,
        "peak_lon": 22.176,
        "season": "leto i rana jesen",
        "start_time_of_day": "rano ujutru",
        "estimated_duration_min": 420,
        "difficulty": "hard",
        "group_size": "2 do 6 osoba",
        "equipment": "planinarske cipele, vetrovka, dovoljno vode (na grebenu nema izvora)",
        "flags": {"is_marked": True, "has_mountain_hut": True},
        "steps": [
            ("Bojanine vode – dom", "Od izvora kroz šumu do planinarskog doma."),
            ("Dom – greben", "Strm uspon na greben Suve planine."),
            ("Greben – Trem", "Uskim grebenom do vrha Trem; potrebna je sigurna noga."),
        ],
    },
    {
        "key": "jankov_kamen",
        "author": NIKOLA,
        "name": "Jankov kamen – grebenska staza",
        "mountain_range": "Golija",
        "trail_type": "ridge",
        "length_km": 11.0,
        "elevation_gain_m": 700,
        "highest_point_m": 1833,
        "peak_lat": 43.336,
        "peak_lon": 20.288,
        "season": "leto",
        "start_time_of_day": "ujutru",
        "estimated_duration_min": 330,
        "difficulty": "medium",
        "group_size": "2 do 10 osoba",
        "equipment": "planinarske cipele, vetrovka, voda",
        "flags": {"is_marked": False, "has_water_source": True},
        "steps": [
            ("Odvraćenica – Bele vode", "Šumskim putem do izvora Bele vode."),
            ("Bele vode – Jankov kamen", "Grebenom do najvišeg vrha Golije."),
        ],
    },
    {
        "key": "pancic_rudiste",
        "author": NIKOLA,
        "name": "Pančićev vrh sa Suvog Rudišta",
        "mountain_range": "Kopaonik",
        "trail_type": "summit",
        "length_km": 6.0,
        "elevation_gain_m": 300,
        "highest_point_m": 2017,
        "peak_lat": 43.274,
        "peak_lon": 20.826,
        "season": "cele godine",
        "start_time_of_day": "bilo kada tokom dana",
        "estimated_duration_min": 150,
        "difficulty": "easy",
        "group_size": "do 20 osoba",
        "equipment": "udobna obuća, topla jakna",
        "flags": {"is_marked": True, "kid_friendly": True, "pets_allowed": True},
        "steps": [
            ("Suvo Rudište – Krst", "Širokim putem pored ski staza."),
            ("Krst – Pančićev vrh", "Kratak uspon do vrha i vidikovca."),
        ],
    },
]

# (trail key, user email, value). midzor and zboriste both have 4.5, but a different
# number of favorites; jankov_kamen has no rating.
_RATINGS: List[Tuple[str, str, int]] = [
    ("midzor", ANA, 5), ("midzor", PETAR, 4), ("midzor", JELENA, 5), ("midzor", NIKOLA, 4),
    ("zboriste", ANA, 4), ("zboriste", MILICA, 5), ("zboriste", MARKO, 4), ("zboriste", STEFAN, 5),
    ("pancic_brzece", PETAR, 5), ("pancic_brzece", MILICA, 4), ("pancic_brzece", JELENA, 3),
    ("tornik", ANA, 3), ("tornik", STEFAN, 4),
    ("siljak", PETAR, 5), ("siljak", MARKO, 5), ("siljak", NIKOLA, 4),
    ("trem", MILICA, 3), ("trem", ANA, 4),
    ("pancic_rudiste", STEFAN, 4), ("pancic_rudiste", MARKO, 3),
]

# (trail key, user email)
_FAVORITES: List[Tuple[str, str]] = [
    ("midzor", ANA), ("midzor", PETAR), ("midzor", MILICA),
    ("zboriste", ANA),
    ("siljak", PETAR), ("siljak", MARKO),
    ("trem", MILICA),
    ("tornik", STEFAN),
]

# (trail key, user email, title, text)
_COMMENTS: List[Tuple[str, str, str, str]] = [
    ("midzor", ANA, "Najlepši pogled", "Sa vrha se vide i Bugarska i pola Srbije. Krenite rano."),
    ("midzor", MARKO, "Napomena autora", "Posle kiše je deo kroz šumu klizav, ponesite štapove."),
    ("pancic_brzece", PETAR, "Dugo, ali vredi", "Uspon je naporan, ali je staza dobro markirana."),
    ("tornik", STEFAN, "Za porodicu", "Išli smo sa decom i psom, bez ikakvih problema."),
    ("zboriste", MILICA, "Kanjon Drine", "Vidikovac je nestvaran, obavezno ponesite foto-aparat."),
    ("siljak", PETAR, "Vrelo leti", "U avgustu je bilo pretoplo, bolje je ići u jesen."),
    ("trem", ANA, "Samo za iskusne", "Greben je uzak i izložen vetru, nije za početnike."),
    ("jankov_kamen", MILICA, "Mirna planina", "Skoro da nismo sreli nikoga, idealno za odmor."),
    ("pancic_rudiste", STEFAN, "Kratko i lako", "Odlično za prvi uspon na Kopaonik."),
]


def seed_trails(users: Dict[str, User]) -> Dict[str, Trail]:
    """Creates the test trails with their steps and returns them by key."""
    trails: Dict[str, Trail] = {}
    for item in _TRAILS:
        trail = Trail(
            author_id=users[item["author"]].id,
            name=item["name"],
            mountain_range=item["mountain_range"],
            trail_type=item["trail_type"],
            length_km=item["length_km"],
            elevation_gain_m=item["elevation_gain_m"],
            highest_point_m=item["highest_point_m"],
            peak_lat=item["peak_lat"],
            peak_lon=item["peak_lon"],
            season=item["season"],
            start_time_of_day=item["start_time_of_day"],
            estimated_duration_min=item["estimated_duration_min"],
            difficulty=item["difficulty"],
            group_size=item["group_size"],
            equipment=item["equipment"],
            image_path=copy_seed_image(f"{item['key']}.jpg"),
            **item["flags"],
        )
        trail.steps = [
            TrailStep(position=index + 1, title=title, description=description)
            for index, (title, description) in enumerate(item["steps"])
        ]
        db.session.add(trail)
        trails[item["key"]] = trail
    db.session.commit()
    return trails


def seed_trail_activity(users: Dict[str, User], trails: Dict[str, Trail]) -> Dict[str, int]:
    """Creates ratings, favorites and comments; returns how many of each were made."""
    for key, email, value in _RATINGS:
        db.session.add(Rating(user_id=users[email].id, trail_id=trails[key].id, value=value))
    for key, email in _FAVORITES:
        db.session.add(Favorite(user_id=users[email].id, trail_id=trails[key].id))
    for key, email, title, text in _COMMENTS:
        db.session.add(Comment(user_id=users[email].id, trail_id=trails[key].id, title=title, text=text))
    db.session.commit()
    return {"ratings": len(_RATINGS), "favorites": len(_FAVORITES), "comments": len(_COMMENTS)}
