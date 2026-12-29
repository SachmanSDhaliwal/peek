import psycopg
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

from app import links, settings

app = FastAPI(title="Peek")


class NewLink(BaseModel):
    url: HttpUrl  # Only accepts http and https links.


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


@app.post("/api/links", status_code=201)
def shorten(new_link: NewLink):
    url = str(new_link.url)
    return {"code": links.create_link(url), "url": url}


@app.get("/api/links/{code}")
def preview(code: str):
    """Say where a link goes, without opening it."""
    return {"code": code, "url": url_or_404(code)}


# POST, not GET, so nobody can share an address that skips the preview.
@app.post("/api/links/{code}/continue")
def continue_to_page(code: str):
    # 303 means "now go and GET this other page".
    return RedirectResponse(url_or_404(code), status_code=303)


def url_or_404(code):
    url = links.find_url(code)
    if url is None:
        raise HTTPException(status_code=404, detail="This link doesn't exist")
    return url
