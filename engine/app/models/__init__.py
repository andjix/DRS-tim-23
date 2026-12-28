"""SQLAlchemy models (database tables).

Every model is imported here, so Flask-Migrate sees all tables.
"""

from app.models.user import User  # noqa: F401
from app.models.trail import Trail, TrailStep  # noqa: F401
from app.models.rating import Rating  # noqa: F401
from app.models.favorite import Favorite  # noqa: F401
from app.models.comment import Comment  # noqa: F401
from app.models.role_request import RoleRequest  # noqa: F401
from app.models.notification import Notification  # noqa: F401
from app.models.crossing import Crossing  # noqa: F401
from app.models.follow import Follow  # noqa: F401