import pytest
from fastapi.testclient import TestClient

from app import cache, links
from app.main import app

client = TestClient(app, follow_redirects=False)
pytestmark = pytest.mark.usefixtures("empty_links")
URL = "https://example.com/popular"


def test_the_second_look_does_not_need_postgres(monkeypatch):
    code = links.create_link(URL)
    assert links.find_url(code) == URL

    def postgres_was_asked(*_):
        raise AssertionError("Postgres was asked")

    monkeypatch.setattr(links, "read_column", postgres_was_asked)
    assert links.find_url(code) == URL


def test_copies_do_not_stay_in_memory_forever():
    code = links.create_link(URL)
    links.find_url(code)
    assert 0 < cache.client.ttl(cache.KEY + code) <= cache.ONE_HOUR


def test_links_still_open_and_count_when_redis_is_down(monkeypatch):
    code = links.create_link(URL)
    monkeypatch.setattr(cache, "client", cache.connect("redis://localhost:1/0"))
    assert client.get(f"/api/links/{code}").json() == {"code": code, "url": URL}
    assert client.post(f"/api/links/{code}/continue").headers["location"] == URL
    assert client.get(f"/api/links/{code}/clicks").json() == {"clicks": 1}
