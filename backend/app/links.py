"""Save links and look them up."""

import secrets
import string

import psycopg

from app import cache
from app.database import pool

CHARACTERS = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_TRIES = 5


class SwitchedOff(Exception):
    pass


def new_code():
    return "".join(secrets.choice(CHARACTERS) for _ in range(CODE_LENGTH))


def create_link(url):
    """Save the link and return its short code."""
    for _ in range(MAX_TRIES):
        code = new_code()
        try:
            with pool.connection() as connection:
                connection.execute("INSERT INTO links (code, url) VALUES (%s, %s)", (code, url))
            return code
        except psycopg.errors.UniqueViolation:
            continue  # Someone already has this code, so try another.
    raise RuntimeError(f"No free short code after {MAX_TRIES} tries")


def find_url(code):
    """Return the full link, or None if there isn't one."""
    if not could_be_a_code(code):
        return None
    url = cache.get_url(code)
    if url is None:
        url = read_url(code)
        if url is not None:
            cache.save_url(code, url)
    return url


def read_url(code):
    """Ask Postgres, which always knows whether a link is switched off."""
    with pool.connection() as connection:
        row = connection.execute("SELECT url, disabled FROM links WHERE code = %s", (code,)).fetchone()
    if row is None:
        return None
    url, disabled = row
    if disabled:
        raise SwitchedOff(code)
    return url


def find_clicks(code):
    """Return the click count, or None if there is no such link. Never cached: it keeps changing."""
    if not could_be_a_code(code):
        return None
    with pool.connection() as connection:
        row = connection.execute("SELECT clicks FROM links WHERE code = %s", (code,)).fetchone()
    return row[0] if row else None


def count_click(code):
    """Add one click and return the full link, or None if there isn't one."""
    if not could_be_a_code(code):
        return None
    with pool.connection() as connection:
        # Postgres does the adding, so clicks at the same moment are all counted.
        row = connection.execute(
            "UPDATE links SET clicks = clicks + 1 WHERE code = %s AND NOT disabled RETURNING url", (code,)
        ).fetchone()
    return row[0] if row else read_url(code)  # Nothing changed: find out if it is missing or off.


def set_disabled(code, disabled):
    """Switch a link off or on. Return whether the link exists."""
    with pool.connection() as connection:
        changed = connection.execute("UPDATE links SET disabled = %s WHERE code = %s", (disabled, code))
    cache.forget(code)  # After Postgres has saved it, so the old answer is not copied back.
    return changed.rowcount == 1


def could_be_a_code(code):
    return len(code) == CODE_LENGTH and code.isalnum()
