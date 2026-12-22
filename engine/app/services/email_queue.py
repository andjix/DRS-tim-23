"""Email queue: services put a message here and the email worker sends it.

The queue is a Redis list, because the worker runs in another container and does
not share memory with the Engine (multiprocessing.Queue works only between a
process and its children).
"""

import json
import logging

from redis.exceptions import RedisError

from app.cache import keys
from app.extensions import redis_client

logger = logging.getLogger(__name__)


def enqueue_email(to: str, subject: str, body: str) -> None:
    """Puts one email at the end of the queue and returns at once, without sending it.

    Call it after the commit: the data is already saved, so a Redis error is
    only logged and does not break the request.
    """
    # attempts: how many times the worker already tried to send this email.
    job = {"to": to, "subject": subject, "body": body, "attempts": 0}
    try:
        redis_client.conn.rpush(keys.EMAIL_QUEUE, json.dumps(job))
    except RedisError as e:
        logger.error("Email to %s was not queued: %s", to, e)
