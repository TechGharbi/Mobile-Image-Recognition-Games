
from uuid import uuid4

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
    payload = {
        **BASE,
        "game_session_id": uuid4().hex,
        **overrides,
    }
    return client.post(URL, json=payload)


def test_save_result_success():
    user = f"user_success_{uuid4().hex}"
    before = get_score_repository().get_user_total(user)

    response = post(user_id=user)

    assert response.status_code == 200
    body = response.json()
    assert body["points_awarded"] == 10
    assert body["total_points"] == before + 10
    assert body["mock"] is True
    assert body["result_id"]


def test_save_result_failure_gives_zero_points():
    user = f"user_zero_{uuid4().hex}"

    response = post(is_success=False, user_id=user)

    assert response.status_code == 200
    body = response.json()
    assert body["points_awarded"] == 0
    assert body["total_points"] == 0


def test_attempts_capped_to_game_maximum():
    response = post(
        attempts=99,
        user_id=f"user_cap_{uuid4().hex}",
    )

    assert response.status_code == 200
    assert response.json()["attempts"] == 3


def test_totals_accumulate():
    user = f"user_accumulate_{uuid4().hex}"

    post(user_id=user)
    response = post(user_id=user)

    assert response.status_code == 200
    assert response.json()["total_points"] == 20


def test_duplicate_session_does_not_add_points_twice():
    repo = get_score_repository()
    user = f"user_duplicate_{uuid4().hex}"
    session_id = uuid4().hex

    first = post(
        user_id=user,
        game_session_id=session_id,
    )
    second = post(
        user_id=user,
        game_session_id=session_id,
    )

    assert first.status_code == 200
    assert second.status_code == 200

    first_body = first.json()
    second_body = second.json()

    assert first_body["result_id"] == second_body["result_id"]
    assert first_body["points_awarded"] == 10
    assert second_body["points_awarded"] == 10
    assert first_body["total_points"] == 10
    assert second_body["total_points"] == 10

    history = repo.get_history(user)
    assert len(history) == 1


def test_duplicate_session_with_different_data_returns_conflict():
    user = f"user_conflict_{uuid4().hex}"
    session_id = uuid4().hex

    first = post(
        user_id=user,
        game_session_id=session_id,
    )
    second = post(
        user_id=user,
        game_session_id=session_id,
        attempts=1,
    )

    assert first.status_code == 200
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "SESSION_CONFLICT"


def test_unknown_game():
    response = post(
        game_id="inconnu",
        user_id=f"user_unknown_game_{uuid4().hex}",
    )

    assert response.status_code == 404


def test_unknown_target():
    response = post(
        target_id="zzz",
        user_id=f"user_unknown_target_{uuid4().hex}",
    )

    assert response.status_code == 404


def test_invalid_attempts():
    response = post(
        attempts=0,
        user_id=f"user_invalid_{uuid4().hex}",
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_history_and_leaderboard_in_repository():
    repo = get_score_repository()
    user = f"user_history_{uuid4().hex}"

    response = post(user_id=user)

    assert response.status_code == 200
    assert len(repo.get_history(user)) == 1
    assert any(
        entry.user_id == user
        for entry in repo.get_leaderboard(limit=100)
    )
