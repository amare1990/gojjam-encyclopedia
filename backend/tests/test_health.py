from types import SimpleNamespace

from fastapi.testclient import TestClient
from pymongo.errors import ServerSelectionTimeoutError

import app.main as main_module


def patch_database_ping(monkeypatch, should_fail=False):
    def mock_ping(command):
        if should_fail:
            raise ServerSelectionTimeoutError("MongoDB unavailable")
        return {"ok": 1}

    fake_client = SimpleNamespace(
        admin=SimpleNamespace(command=mock_ping)
    )

    monkeypatch.setattr(main_module, "client", fake_client)


def test_liveness_returns_alive():
    test_client = TestClient(main_module.app)

    response = test_client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_readiness_returns_ready_when_mongodb_is_available(monkeypatch):
    patch_database_ping(monkeypatch)

    test_client = TestClient(main_module.app)
    response = test_client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
    }


def test_readiness_returns_503_when_mongodb_is_unavailable(monkeypatch):
    patch_database_ping(monkeypatch, should_fail=True)

    test_client = TestClient(main_module.app)
    response = test_client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_legacy_health_endpoint_remains_available(monkeypatch):
    patch_database_ping(monkeypatch)

    test_client = TestClient(main_module.app)
    response = test_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
    }
