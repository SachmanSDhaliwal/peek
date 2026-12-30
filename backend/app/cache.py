"""Quick copies of long links, kept in Redis. Peek works without it, only slower."""

import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from app import settings

KEY = "peek:url:"
ONE_HOUR = 60 * 60


def connect(address):
    # Give up quickly, because Postgres can always answer instead.
    return redis.Redis.from_url(
        address,
        decode_responses=True,
        socket_connect_timeout=0.2,
        socket_timeout=0.2,
        retry=Retry(NoBackoff(), 0),
    )


client = connect(settings.REDIS_URL)


def get_url(code):
    try:
        return client.get(KEY + code)
    except redis.RedisError:
        return None


def save_url(code, url):
    try:
        client.set(KEY + code, url, ex=ONE_HOUR)  # Unused links leave memory by themselves.
    except redis.RedisError:
        pass
