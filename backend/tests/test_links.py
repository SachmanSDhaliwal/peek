import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app import links
from app.main import app

client = TestClient(app, follow_redirects=False)
pytestmark = pytest.mark.usefixtures("empty_links")


def test_a_link_shows_where_it_goes_and_continue_opens_it():
    url = "https://example.com/page?a=1&b=2"
    created = client.post("/api/links", json={"url": url})
    assert created.status_code == 201
    code = created.json()["code"]
    assert len(code) == 6

    preview = client.get(f"/api/links/{code}")
    assert preview.status_code == 200
    assert preview.json() == {"code": code, "url": url}

    opened = client.post(f"/api/links/{code}/continue")
    assert opened.status_code == 303
    assert opened.headers["location"] == url


def test_no_shareable_address_skips_the_preview():
    code = links.create_link("https://example.com")
    assert client.get(f"/api/links/{code}/continue").status_code == 405
    assert client.get(f"/{code}").status_code == 404


@pytest.mark.parametrize("code", ["abc123", "short", "waytoolong", "%00%00%00%00%00%00"])
def test_an_unknown_code_is_not_found(code):
    assert client.get(f"/api/links/{code}").status_code == 404
    assert client.post(f"/api/links/{code}/continue").status_code == 404
    assert client.get(f"/api/links/{code}/clicks").status_code == 404


@pytest.mark.parametrize("url", ["", "hello", "javascript:alert(1)", "file:///etc/passwd"])
def test_only_web_links_are_accepted(url):
    assert client.post("/api/links", json={"url": url}).status_code == 422


def test_shortening_the_same_page_twice_gives_two_codes():
    assert links.create_link("https://example.com") != links.create_link("https://example.com")


def test_two_people_picking_the_same_code_at_once_get_different_codes(monkeypatch):
    both_ready = threading.Barrier(2, timeout=5)
    person = threading.local()
    real_new_code = links.new_code

    def same_first_code():
        if not hasattr(person, "has_tried"):
            person.has_tried = True
            both_ready.wait()  # Wait here so both save at the same moment.
            return "aaaaaa"
        return real_new_code()

    monkeypatch.setattr(links, "new_code", same_first_code)
    urls = ["https://example.com/one", "https://example.com/two"]
    with ThreadPoolExecutor(2) as people:
        codes = list(people.map(links.create_link, urls))

    assert "aaaaaa" in codes
    assert codes[0] != codes[1]
    assert [links.find_url(code) for code in codes] == urls


def test_it_gives_up_when_every_code_is_taken(monkeypatch):
    monkeypatch.setattr(links, "new_code", lambda: "aaaaaa")
    links.create_link("https://example.com/first")
    with pytest.raises(RuntimeError):
        links.create_link("https://example.com/second")
    assert links.find_url("aaaaaa") == "https://example.com/first"


def test_only_continue_counts_as_a_click():
    code = links.create_link("https://example.com")
    client.get(f"/api/links/{code}")
    assert links.find_clicks(code) == 0
    client.post(f"/api/links/{code}/continue")
    assert client.get(f"/api/links/{code}/clicks").json() == {"clicks": 1}


def test_clicks_at_the_same_moment_are_all_counted():
    clicked = links.create_link("https://example.com/popular")
    other = links.create_link("https://example.com/quiet")
    with ThreadPoolExecutor(20) as people:
        list(people.map(links.count_click, [clicked] * 200))
    assert links.find_clicks(clicked) == 200
    assert links.find_clicks(other) == 0
