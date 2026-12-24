"""
Cohérence du VRAI games.json avec classes.json (M5).

Ces tests lisent les fichiers réels par chemin explicite : ils ne sont
PAS redirigés vers games.mock.json par la fixture de conftest.py.
Aucun import de torch ni de transformers (lecture JSON uniquement).
"""

import json
from pathlib import Path

import pytest

from app.services.game_service import GameService

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REAL_GAMES = BACKEND_ROOT / "app" / "data" / "games.json"
M5_CLASSES = BACKEND_ROOT.parent / "ai_model" / "classes.json"

EXPECTED_COUNTS = {"plants": 10, "objects": 12, "traffic_signs": 8}


@pytest.fixture(scope="module")
def service() -> GameService:
    return GameService(games_file=REAL_GAMES)


@pytest.fixture(scope="module")
def games(service):
    return {g.id: g for g in service.list_games(only_active=False)}


@pytest.fixture(scope="module")
def m5():
    raw = json.loads(M5_CLASSES.read_text(encoding="utf-8"))
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def test_real_file_is_not_the_mock_file():
    assert REAL_GAMES.name == "games.json"
    assert REAL_GAMES.is_file() and M5_CLASSES.is_file()


def test_real_file_loads_with_game_service(service):
    assert service.list_games(only_active=False)


def test_exactly_three_games(games):
    assert set(games) == {"plants", "objects", "traffic_signs"}


def test_targets_count_per_game(games):
    assert {gid: len(g.targets) for gid, g in games.items()} == EXPECTED_COUNTS
    assert sum(len(g.targets) for g in games.values()) == 30


def test_model_classes_match_m5_both_ways(games, m5):
    assert set(games) == set(m5)
    for gid, game in games.items():
        backend = [t.model_class for t in game.targets]
        assert len(backend) == len(set(backend)), f"model_class dupliquée dans {gid}"
        assert set(backend) == set(m5[gid]["cibles"]), gid


def test_display_names_match_m5(games, m5):
    for gid, game in games.items():
        for t in game.targets:
            assert t.display_name == m5[gid]["cibles"][t.model_class]["display_name"], t.id


def test_target_ids_follow_convention(games):
    for gid, game in games.items():
        for t in game.targets:
            assert t.id == f"{gid}_{t.model_class}"
            assert t.id.strip()


def test_no_duplicate_target_ids(games):
    ids = [t.id for g in games.values() for t in g.targets]
    assert len(ids) == len(set(ids)) == 30


def test_no_placeholder_anywhere(games):
    for g in games.values():
        for t in g.targets:
            assert t.is_placeholder is False, t.id
            assert "placeholder" not in t.id.lower()
            assert "placeholder" not in t.model_class.lower()
            assert "placeholder" not in t.display_name.lower()


def test_autre_is_never_a_target(games):
    for g in games.values():
        for t in g.targets:
            assert t.model_class.strip().lower() != "autre"
            assert not t.id.endswith("_autre")


def test_game_parameters_are_valid(games):
    expected_points = {"plants": 10, "objects": 10, "traffic_signs": 15}
    for gid, g in games.items():
        assert g.points_per_correct == expected_points[gid]
        assert g.max_attempts == 3
        assert 0.0 <= g.min_confidence <= 1.0
        assert g.min_confidence == 0.5  # valeur temporaire, à valider avec M7
        assert g.category == gid
        assert g.is_active is True