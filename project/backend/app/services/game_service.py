"""
Service métier : catalogue des jeux.

Les jeux sont chargés depuis app/data/games.json. Aucune classe de modèle
n'est codée en dur ici.
"""

import json
import logging
from functools import lru_cache
from pathlib import Path

from app.core.exceptions import NotFoundError
from app.schemas.game import Game

logger = logging.getLogger(__name__)

GAMES_FILE = Path(__file__).resolve().parent.parent / "data" / "games.json"


class GameService:
    """Accès en lecture au catalogue des jeux."""

    def __init__(self, games_file: Path = GAMES_FILE) -> None:
        self._games: dict[str, Game] = self._load(games_file)

    @staticmethod
    def _load(games_file: Path) -> dict[str, Game]:
        with games_file.open(encoding="utf-8") as f:
            raw = json.load(f)
        games = [Game(**g) for g in raw.get("games", [])]
        if any(t.is_placeholder for g in games for t in g.targets):
            logger.warning(
                "games.json contient des cibles PLACEHOLDER : "
                "classes du modèle IA non définitives."
            )
        return {g.id: g for g in games}

    def list_games(self, only_active: bool = True) -> list[Game]:
        games = list(self._games.values())
        return [g for g in games if g.is_active] if only_active else games

    def get_game(self, game_id: str) -> Game:
        game = self._games.get(game_id)
        if game is None or not game.is_active:
            raise NotFoundError(f"Jeu '{game_id}' introuvable.")
        return game


@lru_cache
def get_game_service() -> GameService:
    """Instance unique du service (chargée une seule fois)."""
    return GameService()