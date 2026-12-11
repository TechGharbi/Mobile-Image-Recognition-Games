from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["ai_provider"] == "mock"


def test_health_versioned():
    assert client.get("/api/v1/health").status_code == 200


def test_unknown_route_uses_error_format():
    response = client.get("/inexistant")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"