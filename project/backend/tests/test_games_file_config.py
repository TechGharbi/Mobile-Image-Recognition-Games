"""Tests du paramètre games_file et de l'isolation des tests."""

from pathlib import Path

from app.core.config import Settings, settings
from app.services.game_service import get_game_service

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REAL_GAMES = (BACKEND_ROOT / "app" / "data" / "games.json").resolve()


def test_default_games_file_points_to_real_games_json():
    default = Settings(_env_file=None)
    assert default.games_path == REAL_GAMES
    assert default.games_path.is_file()


def test_games_path_independent_of_working_directory(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert Settings(_env_file=None).games_path == REAL_GAMES


def test_suite_uses_mock_games_file():
    assert settings.games_path.name == "games.mock.json"
    assert {g.id for g in get_game_service().list_games()} == {"plants", "objects"}