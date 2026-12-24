"""Cached lists that depend on trails and ratings: the most popular trails and the top authors."""

import json
import logging
from typing import Any, Callable, Dict, List, Tuple

from redis.exceptions import RedisError

from app.cache import keys
from app.extensions import redis_client

logger = logging.getLogger(__name__)

Items = List[Dict[str, Any]]


def get_cached_list(key: str, ttl_seconds: int, loader: Callable[[], Items]) -> Tuple[Items, bool]:
    """Returns (list, True) from Redis, or calls the loader, saves its result and returns (list, False).

    If Redis is down, the list is simply read from the database every time.
    """
    try:
        saved = redis_client.conn.get(key)
        if saved is not None:
            return json.loads(saved), True
    except RedisError as e:
        logger.warning("List %s was not read from the cache: %s", key, e)

    items = loader()
    try:
        redis_client.conn.set(key, json.dumps(items), ex=ttl_seconds)
    except RedisError as e:
        logger.warning("List %s was not cached: %s", key, e)
    return items, False


def invalidate_trail_lists() -> None:
    """Deletes both cached lists, so the next request reads fresh data from the database.

    Call it after the commit that changed a trail, a rating or a favorite. The data
    is already saved, so a Redis error is only logged (the lists then expire by their TTL).
    """
    try:
        redis_client.conn.delete(keys.POPULAR_TRAILS, keys.TOP_AUTHORS)
    except RedisError as e:
        logger.warning("Trail lists were not deleted from the cache: %s", e)
