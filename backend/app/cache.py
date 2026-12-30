"""Quick copies kept in Redis. Peek works without it, only slower."""

import json

import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from app import settings

KEY = "peek:url:"
DESTINATION_KEY = "peek:destination:"
ONE_HOUR = 60 * 60
TEN_MINUTES = 10 * 60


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
    return get(KEY + code)


def save_url(code, url):
    save(KEY + code, url, ONE_HOUR)  # Unused links leave memory by themselves.


def get_destination(code):
    answer = get(DESTINATION_KEY + code)
    return json.loads(answer) if answer else None


def save_destination(code, answer):
    save(DESTINATION_KEY + code, json.dumps(answer), TEN_MINUTES)  # Short, because sites can change.


def forget(code):
    """Remove every copy about a link. Unlike the others, this fails loudly if Redis is down."""
    client.delete(KEY + code, DESTINATION_KEY + code)


def get(key):
    try:
        return client.get(key)
    except redis.RedisError:
        return None


def save(key, value, seconds):
    try:
        client.set(key, value, ex=seconds)
    except redis.RedisError:
        pass
