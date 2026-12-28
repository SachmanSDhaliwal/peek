from fastapi.testclient import TestClient

from app import settings
from app.main import app

client = TestClient(app)


def test_everything_is_reachable():
    assert client.get("/api/health").json() == {"database": True, "redis": True}


def test_redis_being_down_does_not_break_the_app(monkeypatch):
    monkeypatch.setattr(settings, "REDIS_URL", "redis://localhost:1/0")
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"database": True, "redis": False}


def test_the_database_being_down_is_reported(monkeypatch):
    monkeypatch.setattr(settings, "DATABASE_URL", "postgresql://localhost:1/nothing")
    assert client.get("/api/health").json() == {"database": False, "redis": True}
