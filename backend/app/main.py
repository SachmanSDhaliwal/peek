from contextlib import asynccontextmanager

import psycopg
import redis
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, HttpUrl

from app import cache, destination, limits, links, settings
from app.database import pool
from app.website import add_website


@asynccontextmanager
async def lifespan(app):
    """Open the shared database connections at the start, and close them at the end."""
    pool.open()
    yield
    pool.close()


app = FastAPI(title="Peek", lifespan=lifespan)


@app.exception_handler(links.SwitchedOff)
def switched_off(request, error):
    # Browsers may remember a 410 for good, but the link could be switched back on.
    return JSONResponse(
        {"detail": "This link has been switched off"}, status_code=410, headers={"Cache-Control": "no-store"}
    )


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
def shorten(new_link: NewLink, request: Request):
    if limits.made_too_many(limits.visitor(request)):
        raise HTTPException(
            status_code=429, detail="You've made a lot of links. Please try again in an hour."
        )
    url = str(new_link.url)
    return {"code": links.create_link(url), "url": url}


@app.get("/api/links/{code}")
def preview(code: str):
    """Say where a link goes, without opening it or counting a click."""
    return {"code": code, "url": found(links.find_url(code))}


@app.get("/api/links/{code}/destination")
def where_it_ends_up(code: str):
    """Follow the link's redirects and say where it really ends up."""
    url = found(links.find_url(code))
    answer = cache.get_destination(code)
    if answer is None:
        answer = destination.follow_if_free(url)
        if answer is None:
            return {"url": url, "status": "unknown"}  # Too busy. Not saved, so the next try can work.
        cache.save_destination(code, answer)
    return answer


@app.get("/api/links/{code}/clicks")
def clicks(code: str):
    return {"clicks": found(links.find_clicks(code))}


# POST, not GET, so nobody can share an address that skips the preview.
@app.post("/api/links/{code}/continue")
def continue_to_page(code: str):
    # 303 means "now go and GET this other page".
    try:
        return RedirectResponse(found(links.count_click(code)), status_code=303)
    except links.SwitchedOff:
        return RedirectResponse(f"/{code}", status_code=303)  # Back to the preview, which says so.


def found(result):
    if result is None:
        raise HTTPException(status_code=404, detail="This link doesn't exist")
    return result


# Keep this last: it also answers any one-part address, such as /abc123.
if settings.WEBSITE_FOLDER:
    add_website(app, settings.WEBSITE_FOLDER)
