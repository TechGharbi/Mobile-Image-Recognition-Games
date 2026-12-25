
"""
Stockage SIMULÉ en mémoire (Phase 1).

Les données sont perdues à chaque redémarrage du serveur
et ne sont PAS envoyées à Firebase.
"""

import logging
from threading import Lock

from app.services.firebase.base import (
    GameRecord,
    LeaderboardEntry,
    ScoreRepository,
)

logger = logging.getLogger(__name__)


class MockScoreRepository(ScoreRepository):
    is_mock = True

    def __init__(self) -> None:
        logger.warning(
            "MockScoreRepository actif : les scores sont stockés EN MÉMOIRE, "
            "rien n'est enregistré dans Firebase."
        )
        self._history: list[GameRecord] = []
        self._totals: dict[str, int] = {}
        self._sessions: dict[tuple[str, str], GameRecord] = {}
        self._lock = Lock()

    def save_game(self, record: GameRecord) -> int:
        with self._lock:
            session_key = (record.user_id, record.game_session_id)

            existing = self._sessions.get(session_key)

            if existing is not None:
                return self._totals.get(record.user_id, 0)

            self._sessions[session_key] = record
            self._history.append(record)

            self._totals[record.user_id] = (
                self._totals.get(record.user_id, 0) + record.points
            )

            return self._totals[record.user_id]

    def get_game_by_session(
        self,
        user_id: str,
        game_session_id: str,
    ) -> GameRecord | None:
        with self._lock:
            return self._sessions.get((user_id, game_session_id))

    def get_history(self, user_id: str, limit: int = 50) -> list[GameRecord]:
        with self._lock:
            games = [r for r in self._history if r.user_id == user_id]

        return sorted(
            games,
            key=lambda r: r.played_at,
            reverse=True,
        )[:limit]

    def get_leaderboard(self, limit: int = 10) -> list[LeaderboardEntry]:
        with self._lock:
            ranked = sorted(
                self._totals.items(),
                key=lambda kv: kv[1],
                reverse=True,
            )

        return [
            LeaderboardEntry(rank=i + 1, user_id=uid, total_points=pts)
            for i, (uid, pts) in enumerate(ranked[:limit])
        ]

    def get_user_total(self, user_id: str) -> int:
        with self._lock:
            return self._totals.get(user_id, 0)
