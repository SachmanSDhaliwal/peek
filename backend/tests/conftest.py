import os

# Set before the app loads, so tests never touch development data.
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", "postgresql://localhost/peek_test")
os.environ["REDIS_URL"] = os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/1")

import psycopg  # noqa: E402
import pytest  # noqa: E402

from app import cache, settings  # noqa: E402
from app.create_tables import create_tables  # noqa: E402
from app.database import pool  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def tables():
    create_tables()
    with pool:
        yield


@pytest.fixture
def empty_links(tables):
    with psycopg.connect(settings.DATABASE_URL) as connection:
        connection.execute("TRUNCATE links")
    for key in cache.client.scan_iter(cache.KEY + "*"):
        cache.client.delete(key)
