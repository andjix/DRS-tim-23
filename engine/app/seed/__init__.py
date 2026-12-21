"""`flask seed` command: clears all tables and fills them with test data (PLAN_RADA.md, chapter 5).

Flask CLI command (not from the exercises, standard Flask). Every team member
adds a call for their own data in seed_all(), in the order of dependencies:
users -> trails -> ratings/favorites/comments -> crossings/follows -> requests/notifications.
"""

import click
from flask import Flask

from app.extensions import db
from app.seed.users import seed_users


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
    # Next: seed_trails(users), seed_ratings(...), seed_crossings(...), ...


def register_seed_command(app: Flask) -> None:
    """Adds the `flask seed` command to the app."""

    @app.cli.command("seed")
    def seed_command() -> None:
        """Clears the database and fills it with test data."""
        seed_all()
        click.echo("Seed done.")
