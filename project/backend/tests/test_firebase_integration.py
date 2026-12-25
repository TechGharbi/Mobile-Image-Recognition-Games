
"""
Tests d'intégration Firebase avec Firestore Emulator.

Ces tests vérifient :
- La sauvegarde d'une partie.
- L'idempotence (pas de double comptabilisation).
- La récupération d'une partie.
- La récupération de l'historique.
- La récupération du total des points.

Les tests sont ignorés si Firestore Emulator n'est pas configuré.
"""

import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest

# Ne jamais exécuter ces tests contre Firebase Production.
EMULATOR_HOST = os.getenv("FIRESTORE_EMULATOR_HOST")


@pytest.fixture
def firebase_repository():
    """Crée un repository Firebase uniquement avec l'Emulator."""

    if not EMULATOR_HOST:
        pytest.skip(
            "Firestore Emulator non configuré. "
            "Définir FIRESTORE_EMULATOR_HOST pour exécuter ce test."
        )

    from app.services.firebase.firebase_service import (
        FirebaseScoreRepository,
    )

    from app.services.firebase.base import GameRecord

    repository = FirebaseScoreRepository()

    # Identifiants uniques pour isoler chaque test.
    user_id = f"pytest_user_{uuid4().hex}"
    session_id = f"pytest_session_{uuid4().hex}"

    record = GameRecord(
        id=str(uuid4()),
        game_session_id=session_id,
        user_id=user_id,
        game_id="objects",
        game_name="Objects",
        target_id="objects_chaise",
        attempts=1,
        is_success=True,
        points=10,
        played_at=datetime.now(timezone.utc),
    )

    return repository, record


def test_firebase_save_game(firebase_repository):
    """Vérifie qu'une nouvelle partie est sauvegardée."""

    repository, record = firebase_repository

    total = repository.save_game(record)

    assert total == 10

    saved_game = repository.get_game_by_session(
        record.user_id,
        record.game_session_id,
    )

    assert saved_game is not None
    assert saved_game.game_session_id == record.game_session_id
    assert saved_game.user_id == record.user_id
    assert saved_game.points == 10


def test_firebase_idempotency(firebase_repository):
    """Vérifie que la même partie ne rapporte pas deux fois les points."""

    repository, record = firebase_repository

    first_total = repository.save_game(record)
    second_total = repository.save_game(record)

    assert first_total == 10
    assert second_total == 10

    database_total = repository.get_user_total(record.user_id)

    assert database_total == 10


def test_firebase_get_user_total(firebase_repository):
    """Vérifie la lecture du total des points."""

    repository, record = firebase_repository

    repository.save_game(record)

    total = repository.get_user_total(record.user_id)

    assert total == 10


def test_firebase_get_history(firebase_repository):
    """Vérifie la récupération de l'historique des parties."""

    repository, record = firebase_repository

    repository.save_game(record)

    history = repository.get_history(record.user_id)

    assert len(history) == 1
    assert history[0].game_session_id == record.game_session_id
    assert history[0].points == 10


def test_firebase_get_game_not_found(firebase_repository):
    """Vérifie qu'une session inexistante retourne None."""

    repository, record = firebase_repository

    result = repository.get_game_by_session(
        record.user_id,
        "session_inexistante",
    )

    assert result is None


def test_firebase_empty_user_total(firebase_repository):
    """Vérifie qu'un utilisateur sans parties possède 0 point."""

    repository, record = firebase_repository

    total = repository.get_user_total(record.user_id)

    assert total == 0
