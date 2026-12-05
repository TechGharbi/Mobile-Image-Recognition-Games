from fastapi.testclient import TestClient

from app.main import app
from app.services.firebase.factory import get_score_repository

client = TestClient(app)
URL = "/api/v1/results"

BASE = {
    "game_id": "plants",
    "user_id": "user_results_test",
    "target_id": "plants_01",
    "attempts": 2,
    "is_success": True,
}


def post(**overrides):
    return client.post(URL, json={**BASE, **overrides})


def test_save_result_success():
    before = get_score_repository().get_user_total("user_results_test")
    response = post()
    assert response.status_code == 200
    body = response.json()
    assert body["points_awarded"] == 10
    assert body["total_points"] == before + 10
    assert body["mock"] is True  # sauvegarde simulée en Phase 1
    assert body["result_id"]


def test_save_result_failure_gives_zero_points():
    body = post(is_success=False, user_id="user_zero").json()
    assert body["points_awarded"] == 0
    assert body["total_points"] == 0


def test_attempts_capped_to_game_maximum():
    body = post(attempts=99, user_id="user_cap").json()
    assert body["attempts"] == 3  # max_attempts du jeu


def test_totals_accumulate():
    user = "user_accumulate"
    post(user_id=user)
    body = post(user_id=user).json()
    assert body["total_points"] == 20


def test_unknown_game():
    response = post(game_id="inconnu")
    assert response.status_code == 404


def test_unknown_target():
    assert post(target_id="zzz").status_code == 404


def test_invalid_attempts():
    response = post(attempts=0)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_history_and_leaderboard_in_repository():
    repo = get_score_repository()
    user = "user_history"
    post(user_id=user)
    assert len(repo.get_history(user)) >= 1
    assert any(e.user_id == user for e in repo.get_leaderboard(limit=100))