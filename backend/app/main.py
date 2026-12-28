import psycopg
import redis
from fastapi import FastAPI

from app import settings

app = FastAPI(title="Peek")


@app.get("/api/health")
def health():
    """Say whether the database and Redis can be reached."""
    return {"database": database_works(), "redis": redis_works()}


def database_works():
    try:
        with psycopg.connect(settings.DATABASE_URL, connect_timeout=2) as connection:
            connection.execute("SELECT 1")
        return True
    except psycopg.Error:
        return False


def redis_works():
    try:
        with redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as client:
            return bool(client.ping())
    except redis.RedisError:
        return False
