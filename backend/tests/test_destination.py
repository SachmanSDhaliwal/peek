import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from fastapi.testclient import TestClient

from app import destination, links
from app.main import app

PUBLIC = "93.184.215.14"


@pytest.fixture
def lookups(monkeypatch):
    """Decide what each site name points to, and record every lookup."""
    names, asked = {}, []

    def fake_lookup(host, *_):
        asked.append(host)
        if host not in names:
            raise socket.gaierror("No such site")
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 0)) for ip in names[host]]

    monkeypatch.setattr(destination, "getaddrinfo", fake_lookup)
    return names, asked


@pytest.fixture
def site(monkeypatch, lookups):
    """A small real website. Public addresses are sent to it instead of the internet."""
    visits = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            visits.append(self.headers["Host"] + self.path)
            if self.path == "/slow":
                self.wfile.write(b"HTTP/1.1 200 OK\r\nX-Slow: ")
                try:
                    for _ in range(12):
                        self.wfile.write(b"x")
                        time.sleep(0.1)
                except OSError:
                    pass
                return
            target = {
                "/one": "http://second.test/two",
                "/two": "/three?a=1",
                "/loop": "/loop",
                "/to-private": "http://inside.test/secret",
                "/to-local": "http://127.0.0.1/",
                "/to-redis": "http://second.test:6379/",
                "/to-script": "javascript:alert(1)",
            }.get(self.path)
            self.send_response(302 if target else 200)
            if target:
                self.send_header("Location", target)
            self.end_headers()

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, args=[0.01], daemon=True).start()
    names, _ = lookups
    names |= {
        "first.test": [PUBLIC],
        "second.test": [PUBLIC],
        "inside.test": ["10.0.0.5"],
        "127.0.0.1": ["127.0.0.1"],
    }
    connect = socket.create_connection

    def connect_to_site(address, timeout):
        assert address[0] == PUBLIC, f"Tried to visit {address}"
        return connect(server.server_address, timeout=timeout)

    monkeypatch.setattr(destination, "create_connection", connect_to_site)
    yield visits
    server.shutdown()
    server.server_close()


def test_it_follows_redirects_to_the_final_page(site):
    assert destination.follow("http://first.test/one") == {
        "url": "http://second.test/three?a=1",
        "status": "arrived",
    }
    assert site == ["first.test/one", "second.test/two", "second.test/three?a=1"]


@pytest.mark.parametrize("path", ["/to-private", "/to-local"])
def test_a_redirect_to_a_private_address_is_never_visited(site, path):
    assert destination.follow("http://first.test" + path)["status"] == "private"
    assert site == ["first.test" + path]


@pytest.mark.parametrize("path", ["/loop", "/to-redis", "/to-script"])
def test_it_stops_at_endless_redirects_and_odd_addresses(site, path):
    assert destination.follow("http://first.test" + path)["status"] == "unknown"
    assert len(site) <= destination.MAX_VISITS


def test_a_site_that_replies_very_slowly_cannot_keep_us_waiting(site, monkeypatch):
    monkeypatch.setattr(destination, "SECONDS_PER_VISIT", 0.3)
    started = time.monotonic()
    destination.follow("http://first.test/slow")
    assert time.monotonic() - started < 1


@pytest.mark.parametrize(
    "ip",
    [
        "127.0.0.1",
        "10.1.2.3",
        "172.16.0.1",
        "192.168.1.1",
        "169.254.169.254",
        "100.64.0.1",
        "0.0.0.0",
        "224.0.0.1",
    ],
)
def test_private_addresses_are_refused(lookups, ip):
    names, _ = lookups
    names["sneaky.test"] = [PUBLIC, ip]
    assert destination.follow("http://sneaky.test/")["status"] == "private"


def test_each_name_is_looked_up_once_so_it_cannot_change_after_the_check(site, lookups):
    destination.follow("http://first.test/")
    assert lookups[1] == ["first.test"]


def test_a_site_that_does_not_exist_is_unknown(lookups):
    assert destination.follow("http://missing.test/") == {"url": "http://missing.test/", "status": "unknown"}


@pytest.mark.usefixtures("empty_links")
def test_the_answer_is_remembered_so_the_site_is_not_visited_every_time(site):
    client = TestClient(app)
    code = links.create_link("http://first.test/one")
    expected = {"url": "http://second.test/three?a=1", "status": "arrived"}
    for _ in range(2):
        assert client.get(f"/api/links/{code}/destination").json() == expected
    assert len(site) == 3
    assert links.find_clicks(code) == 0


@pytest.mark.usefixtures("empty_links")
def test_an_unknown_code_has_no_destination():
    assert TestClient(app).get("/api/links/abc123/destination").status_code == 404


@pytest.mark.usefixtures("empty_links")
def test_when_too_many_links_are_being_followed_it_says_unknown_and_can_try_again(site, monkeypatch):
    client = TestClient(app)
    code = links.create_link("http://first.test/")
    monkeypatch.setattr(destination, "places", threading.BoundedSemaphore(1))
    with destination.places:
        assert client.get(f"/api/links/{code}/destination").json()["status"] == "unknown"
        assert site == []
    assert client.get(f"/api/links/{code}/destination").json()["status"] == "arrived"
