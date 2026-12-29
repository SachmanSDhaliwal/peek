"""Save links and look them up."""

import secrets
import string

import psycopg

from app import settings

CHARACTERS = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_TRIES = 5


def new_code():
    return "".join(secrets.choice(CHARACTERS) for _ in range(CODE_LENGTH))


def create_link(url):
    """Save the link and return its short code."""
    for _ in range(MAX_TRIES):
        code = new_code()
        try:
            with psycopg.connect(settings.DATABASE_URL) as connection:
                connection.execute("INSERT INTO links (code, url) VALUES (%s, %s)", (code, url))
            return code
        except psycopg.errors.UniqueViolation:
            continue  # Someone already has this code, so try another.
    raise RuntimeError(f"No free short code after {MAX_TRIES} tries")


def find_url(code):
    """Return the full link for a short code, or None if there isn't one."""
    if len(code) != CODE_LENGTH or not code.isalnum():
        return None
    with psycopg.connect(settings.DATABASE_URL) as connection:
        row = connection.execute("SELECT url FROM links WHERE code = %s", (code,)).fetchone()
    return row[0] if row else None
