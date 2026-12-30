
"""Fixtures communes : isolation des tests de l'environnement réel."""

from pathlib import Path

import pytest

from app.core.config import settings
from app.services.game_service import get_game_service
from app.services.ai.factory import get_classifier
from app.services.firebase.factory import get_score_repository

MOCK_GAMES_FILE = (
    Path(__file__).resolve().parent.parent
    / "app"
    / "data"
    / "games.mock.json"
)


@pytest.fixture(autouse=True)
def isolate_test_environment(monkeypatch):
    """
    Tous les tests utilisent :
    - games.mock.json
    - MockClassifier
    - MockScoreRepository

    Les paramètres réels du fichier .env restent inchangés.
    """

    # Isoler les jeux
    monkeypatch.setattr(settings, "games_file", str(MOCK_GAMES_FILE))

    # Isoler le fournisseur IA
    monkeypatch.setattr(settings, "ai_provider", "mock")

    # Isoler le stockage
    monkeypatch.setattr(settings, "storage_provider", "mock")

    # Vider les caches avant le test
    get_game_service.cache_clear()
    get_classifier.cache_clear()
    get_score_repository.cache_clear()

    yield

    # Vider les caches après le test
    get_game_service.cache_clear()
    get_classifier.cache_clear()
    get_score_repository.cache_clear()