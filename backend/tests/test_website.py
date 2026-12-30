from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.website import add_website


def test_the_website_answers_page_addresses_but_not_other_ones(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("script")
    (tmp_path / "index.html").write_text("the page")
    (tmp_path / "favicon.svg").write_text("<svg/>")
    app = FastAPI()
    add_website(app, tmp_path)
    client = TestClient(app)

    assert client.get("/").text == client.get("/abc123").text == "the page"
    assert client.get("/assets/app.js").text == "script"
    assert client.get("/favicon.svg").headers["content-type"].startswith("image/svg+xml")
    assert client.get("/api/links/abc123").status_code == 404
    assert client.get("/assets/../index.html/secret").status_code == 404
