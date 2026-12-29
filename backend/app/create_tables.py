"""Create any missing tables. Run with: python -m app.create_tables"""

from pathlib import Path

import psycopg

from app import settings


def create_tables():
    schema = Path(__file__).with_name("schema.sql").read_text()
    with psycopg.connect(settings.DATABASE_URL) as connection:
        connection.execute(schema)


if __name__ == "__main__":
    create_tables()
