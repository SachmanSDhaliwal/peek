"""Limit how many links each visitor can make."""

import redis

from app import cache, settings

KEY = "peek:made:"
ONE_HOUR = 60 * 60


def made_too_many(visitor):
    """Count one more link for this visitor, and say whether they are over the limit."""
    key = KEY + visitor
    try:
        with cache.client.pipeline() as steps:  # Both steps happen together, or not at all.
            steps.set(key, 0, ex=ONE_HOUR, nx=True)  # First link: start at 0 with a one-hour timer.
            steps.incr(key)
            _, made = steps.execute()
    except redis.RedisError:
        return False  # We cannot count without Redis, so let people carry on.
    return made > settings.LINKS_PER_HOUR
