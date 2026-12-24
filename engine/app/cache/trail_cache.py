"""Cached lists that depend on trails and ratings: the most popular trails and the top authors."""

import logging

from redis.exceptions import RedisError

from app.cache import keys
from app.extensions import redis_client

logger = logging.getLogger(__name__)


def invalidate_trail_lists() -> None:
    """Deletes both cached lists, so the next request reads fresh data from the database.

    Call it after the commit that changed a trail, a rating or a favorite. The data
    is already saved, so a Redis error is only logged (the lists then expire by their TTL).
    """
    try:
        redis_client.conn.delete(keys.POPULAR_TRAILS, keys.TOP_AUTHORS)
    except RedisError as e:
        logger.warning("Trail lists were not deleted from the cache: %s", e)
