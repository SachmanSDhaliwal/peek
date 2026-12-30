import pytest
from fastapi.testclient import TestClient

from app import cache, links
from app.main import app

client = TestClient(app, follow_redirects=False)
pytestmark = pytest.mark.usefixtures("empty_links")
URL = "https://example.com/bad"


def test_a_switched_off_link_stops_at_once_even_if_it_was_just_opened():
    code = links.create_link(URL)
    assert client.get(f"/api/links/{code}").status_code == 200  # Redis now has a copy.
    assert links.set_disabled(code, True)

    refused = client.get(f"/api/links/{code}")
    assert refused.status_code == 410
    assert refused.headers["cache-control"] == "no-store"
    assert client.get(f"/api/links/{code}/destination").status_code == 410
    assert client.post(f"/api/links/{code}/continue").headers["location"] == f"/{code}"
    assert links.find_clicks(code) == 0


def test_an_old_copy_in_redis_can_never_let_someone_continue():
    code = links.create_link(URL)
    links.set_disabled(code, True)
    cache.save_url(code, URL)
    assert client.post(f"/api/links/{code}/continue").headers["location"] == f"/{code}"


def test_a_link_can_be_switched_back_on():
    code = links.create_link(URL)
    links.set_disabled(code, True)
    links.set_disabled(code, False)
    assert client.post(f"/api/links/{code}/continue").headers["location"] == URL


def test_an_unknown_link_cannot_be_switched_off():
    assert not links.set_disabled("abc123", True)
