"""Keep a few database connections open and share them between requests."""

from psycopg_pool import ConnectionPool

from app import settings

# "check" replaces a connection that has gone dead, for example after Postgres restarts.
pool = ConnectionPool(
    settings.DATABASE_URL,
    min_size=2,
    max_size=10,
    timeout=5,
    check=ConnectionPool.check_connection,
    open=False,
)
