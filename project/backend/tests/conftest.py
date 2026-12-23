"""Fixtures communes : isole les tests du vrai games.json."""

from pathlib import Path

import pytest

from app.core.config import settings
from app.services.game_service import get_game_service

MOCK_GAMES_FILE = (
    Path(__file__).resolve().parent.parent / "app" / "data" / "games.mock.json"
)


@pytest.fixture(autouse=True)
def use_mock_games(monkeypatch):
    """Tous les tests utilisent games.mock.json, jamais le vrai games.json."""
    monkeypatch.setattr(settings, "games_file", str(MOCK_GAMES_FILE))
    get_game_service.cache_clear()
    yield
    get_game_service.cache_clear()