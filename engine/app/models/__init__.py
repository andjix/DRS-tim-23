"""SQLAlchemy models (database tables).

Every model is imported here, so Flask-Migrate sees all tables.
"""

from app.models.user import User  # noqa: F401
