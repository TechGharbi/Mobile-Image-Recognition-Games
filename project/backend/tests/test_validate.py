from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
URL = "/api/v1/validate"

BASE = {
    "game_id": "plants",
    "user_id": "user_test",
    "target_id": "plants_01",
    "predicted_class": "PLACEHOLDER_plant_1",
    "confidence": 0.9,
    "attempt_number": 1,
}


def post(**overrides):
    return client.post(URL, json={**BASE, **overrides})


def test_validate_correct():
    response = post()
    assert response.status_code == 200
    body = response.json()
    assert body["is_correct"] is True
    assert body["reason"] == "correct"
    assert body["points_awarded"] == 10
    assert body["attempts_remaining"] == 2
    assert body["mock"] is True


def test_validate_case_insensitive():
    assert post(predicted_class="  placeholder_PLANT_1 ").json()["is_correct"] is True


def test_validate_wrong_class():
    body = post(predicted_class="PLACEHOLDER_plant_2").json()
    assert body["is_correct"] is False
    assert body["reason"] == "wrong_class"
    assert body["points_awarded"] == 0


def test_validate_low_confidence():
    body = post(confidence=0.3).json()
    assert body["is_correct"] is False
    assert body["reason"] == "low_confidence"
    assert body["points_awarded"] == 0


def test_validate_max_attempts_reached():
    body = post(attempt_number=4).json()
    assert body["reason"] == "max_attempts_reached"
    assert body["points_awarded"] == 0
    assert body["attempts_remaining"] == 0


def test_validate_unknown_game():
    response = post(game_id="inconnu")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_validate_unknown_target():
    assert post(target_id="zzz").status_code == 404


def test_validate_invalid_confidence():
    response = post(confidence=1.5)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"