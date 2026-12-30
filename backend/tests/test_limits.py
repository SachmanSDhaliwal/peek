from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app import cache, limits, settings
from app.main import app

pytestmark = pytest.mark.usefixtures("empty_links")


@pytest.fixture(autouse=True)
def three_an_hour(monkeypatch):
    monkeypatch.setattr(settings, "LINKS_PER_HOUR", 3)


def make_link(visitor):
    client = TestClient(app, client=(visitor, 1234))
    return client.post("/api/links", json={"url": "https://example.com"}).status_code


def test_each_visitor_has_their_own_limit():
    assert [make_link("203.0.113.1") for _ in range(4)] == [201, 201, 201, 429]
    assert make_link("203.0.113.2") == 201


def test_links_made_at_the_same_moment_are_all_counted():
    with ThreadPoolExecutor(20) as people:
        refused = list(people.map(limits.made_too_many, ["203.0.113.1"] * 20))
    assert refused.count(False) == 3


def test_the_hour_starts_at_the_first_link_and_is_not_extended():
    make_link("203.0.113.1")
    cache.client.expire(limits.KEY + "203.0.113.1", 100)
    make_link("203.0.113.1")
    assert 0 < cache.client.ttl(limits.KEY + "203.0.113.1") <= 100


def test_people_can_still_make_links_when_redis_is_down(monkeypatch):
    monkeypatch.setattr(cache, "client", cache.connect("redis://localhost:1/0"))
    assert [make_link("203.0.113.1") for _ in range(5)] == [201] * 5
