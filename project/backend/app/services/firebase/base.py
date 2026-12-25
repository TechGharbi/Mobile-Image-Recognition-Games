
"""
Interface de stockage des scores et de l'historique.
"""

from abc import ABC, abstractmethod
from datetime import datetime

from pydantic import BaseModel, Field


class GameRecord(BaseModel):
    """Une partie enregistrée dans l'historique."""

    id: str
    game_session_id: str
    user_id: str
    game_id: str
    game_name: str
    target_id: str
    attempts: int = Field(..., ge=1)
    is_success: bool
    points: int = Field(..., ge=0)
    played_at: datetime


class LeaderboardEntry(BaseModel):
    """Une ligne du classement général."""

    rank: int
    user_id: str
    total_points: int


class ScoreRepository(ABC):
    """Interface commune aux stockages de scores."""

    is_mock: bool = False

    @abstractmethod
    def save_game(self, record: GameRecord) -> int:
        """
        Enregistre une partie sans doubler les points si la session
        existe déjà.

        Returns:
            Le total actuel de points de l'utilisateur.
        """
        raise NotImplementedError

    @abstractmethod
    def get_game_by_session(
        self,
        user_id: str,
        game_session_id: str,
    ) -> GameRecord | None:
        """Retourne une session déjà enregistrée, ou None."""
        raise NotImplementedError

    @abstractmethod
    def get_history(self, user_id: str, limit: int = 50) -> list[GameRecord]:
        """Historique des parties d'un utilisateur, plus récentes d'abord."""
        raise NotImplementedError

    @abstractmethod
    def get_leaderboard(self, limit: int = 10) -> list[LeaderboardEntry]:
        """Classement général, du meilleur au moins bon."""
        raise NotImplementedError

    @abstractmethod
    def get_user_total(self, user_id: str) -> int:
        """Total de points d'un utilisateur (0 s'il n'a jamais joué)."""
        raise NotImplementedError
