import pytest
from sqlalchemy.exc import OperationalError

from app.api import health


def test_live_does_not_need_the_database(client):
    assert client.get("/live").status_code == 200


def test_health_ok(client, monkeypatch):
    monkeypatch.setattr(health, "check_database", lambda: "0.8.0")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected", "pgvector": "0.8.0"}


def test_health_database_down(client, monkeypatch):
    def fail():
        raise OperationalError("SELECT 1", {}, Exception("password=hunter2"))

    monkeypatch.setattr(health, "check_database", fail)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "disconnected",
        "pgvector": None,
    }


def test_health_pgvector_missing(client, monkeypatch):
    monkeypatch.setattr(health, "check_database", lambda: None)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["database"] == "connected"


@pytest.mark.integration
def test_health_against_real_database(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["pgvector"]
