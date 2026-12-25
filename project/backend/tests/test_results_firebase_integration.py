
"""
Tests d'intégration de l'endpoint Results avec Firestore Emulator.

Vérifie le fonctionnement complet :
HTTP -> FastAPI -> FirebaseScoreRepository -> Firestore Emulator.
"""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.services.firebase.factory import get_score_repository


client = TestClient(app)
URL = "/api/v1/results"


@pytest.fixture
def firebase_api():
    """
    Configure Firebase comme stockage pour ce test uniquement.

    Le cache du repository est vidé avant et après chaque test.
    """

    if not __import__("os").getenv("FIRESTORE_EMULATOR_HOST"):
        pytest.skip(
            "Firestore Emulator non configuré."
        )

    # Forcer Firebase sans modifier le fichier .env.
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(settings, "storage_provider", "firebase")

    # Éviter de réutiliser une ancienne instance Mock.
    get_score_repository.cache_clear()

    repository = get_score_repository()

    assert repository.is_mock is False

    user_id = f"firebase_api_user_{uuid4().hex}"

    payload = {
        "game_id": "plants",
        "user_id": user_id,
        "target_id": "plants_01",
        "attempts": 2,
        "is_success": True,
        "game_session_id": uuid4().hex,
    }

    yield repository, payload

    # Nettoyage du cache et restauration de la configuration.
    get_score_repository.cache_clear()
    monkeypatch.undo()


def test_firebase_api_save_result(firebase_api):
    """Vérifie la sauvegarde HTTP d'une nouvelle partie."""

    repository, payload = firebase_api

    response = client.post(URL, json=payload)

    assert response.status_code == 200

    body = response.json()

    assert body["user_id"] == payload["user_id"]
    assert body["game_id"] == payload["game_id"]
    assert body["points_awarded"] == 10
    assert body["total_points"] == 10
    assert body["mock"] is False
    assert body["result_id"]

    # Vérification directe dans Firestore.
    saved_game = repository.get_game_by_session(
        payload["user_id"],
        payload["game_session_id"],
    )

    assert saved_game is not None
    assert saved_game.points == 10


def test_firebase_api_duplicate_does_not_add_points(firebase_api):
    """Vérifie que deux requêtes identiques ne doublent pas les points."""

    repository, payload = firebase_api

    first_response = client.post(URL, json=payload)
    second_response = client.post(URL, json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_body = first_response.json()
    second_body = second_response.json()

    assert first_body["result_id"] == second_body["result_id"]

    assert first_body["points_awarded"] == 10
    assert second_body["points_awarded"] == 10

    assert first_body["total_points"] == 10
    assert second_body["total_points"] == 10

    assert repository.get_user_total(payload["user_id"]) == 10

    history = repository.get_history(payload["user_id"])

    assert len(history) == 1


def test_firebase_api_session_conflict(firebase_api):
    """Vérifie le conflit si une session est réutilisée avec d'autres données."""

    repository, payload = firebase_api

    first_response = client.post(URL, json=payload)

    modified_payload = {
        **payload,
        "attempts": 1,
    }

    second_response = client.post(URL, json=modified_payload)

    assert first_response.status_code == 200

    assert second_response.status_code == 409

    assert (
        second_response.json()["error"]["code"]
        == "SESSION_CONFLICT"
    )

    # Le conflit ne doit pas modifier les points.
    assert repository.get_user_total(payload["user_id"]) == 10

    history = repository.get_history(payload["user_id"])

    assert len(history) == 1


def test_firebase_api_failed_game_awards_zero(firebase_api):
    """Vérifie qu'une partie échouée ne rapporte aucun point."""

    repository, payload = firebase_api

    payload["is_success"] = False

    response = client.post(URL, json=payload)

    assert response.status_code == 200

    body = response.json()

    assert body["points_awarded"] == 0
    assert body["total_points"] == 0
    assert body["mock"] is False

    assert repository.get_user_total(payload["user_id"]) == 0
