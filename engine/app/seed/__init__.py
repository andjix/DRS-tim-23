"""`flask seed` command: clears all tables and fills them with test data (PLAN_RADA.md, chapter 5).

Flask CLI command (not from the exercises, standard Flask). Every team member
adds a call for their own data in seed_all(), in the order of dependencies:
users -> trails -> ratings/favorites/comments -> crossings/follows -> requests/notifications.
"""

import click
from flask import Flask

from app.cache.trail_cache import invalidate_trail_lists
from app.extensions import db
from app.seed.notifications import seed_notifications
from app.seed.role_requests import seed_role_requests
from app.seed.trails import seed_trail_activity, seed_trails
from app.seed.users import seed_users
from app.seed.crossings import seed_crossings

def clear_tables() -> None:
    """Deletes all rows, children first (reverse order of foreign keys).

    Tables are not dropped, so the schema stays as the migrations made it.
    """
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.commit()


def seed_all() -> None:
    """Fills the database with test data."""
    clear_tables()
    users = seed_users()
    click.echo(f"Users: {len(users)}")
    trails = seed_trails(users)
    click.echo(f"Trails: {len(trails)}")
    activity = seed_trail_activity(users, trails)
    click.echo(
        "Ratings: {ratings}, favorites: {favorites}, comments: {comments}".format(**activity)
    )
    log = seed_crossings(users, trails)
    click.echo("Crossings: {crossings}, follows: {follows}".format(**log))
    # Next: seed_crossings(...), ...
    click.echo(f"Role requests: {seed_role_requests(users)}")
    click.echo(f"Notifications: {seed_notifications(users, trails)}")
    # The cached lists still have the old trails and authors, so they are deleted too.
    invalidate_trail_lists()


def register_seed_command(app: Flask) -> None:
    """Adds the `flask seed` command to the app."""

    @app.cli.command("seed")
    def seed_command() -> None:
        """Clears the database and fills it with test data."""
        seed_all()
        click.echo("Seed done.")
