from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_games():
    response = client.get("/api/v1/games")
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == len(body["games"]) >= 2
    assert {"id", "name", "points_per_correct", "targets_count"} <= set(
        body["games"][0]
    )


def test_get_game():
    response = client.get("/api/v1/games/plants")
    assert response.status_code == 200
    game = response.json()["game"]
    assert game["id"] == "plants"
    assert len(game["targets"]) >= 1
    assert game["targets"][0]["is_placeholder"] is True


def test_get_game_not_found():
    response = client.get("/api/v1/games/inconnu")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"