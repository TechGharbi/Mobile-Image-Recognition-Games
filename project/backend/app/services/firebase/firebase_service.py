"""
Implémentation Firestore (SQUELETTE, NON BRANCHÉE ET NON TESTÉE).

Structure Firestore proposée (à valider avec les Membres 3 et 6) :

    users/{user_id}                 -> { total_points: int }
    users/{user_id}/games/{game_id} -> GameRecord (historique)

Le total est mis à jour dans une TRANSACTION pour éviter les conflits
quand deux parties se terminent en même temps.
"""

import logging

import firebase_admin
from firebase_admin import credentials, firestore

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.services.firebase.base import (
    GameRecord,
    LeaderboardEntry,
    ScoreRepository,
)

logger = logging.getLogger(__name__)


def _init_firebase() -> None:
    """Initialise Firebase Admin une seule fois."""
    if firebase_admin._apps:
        return
    if not settings.firebase_credentials_path:
        raise ServiceUnavailableError(
            "FIREBASE_CREDENTIALS_PATH n'est pas défini dans le fichier .env."
        )
    cred = credentials.Certificate(settings.firebase_credentials_path)
    firebase_admin.initialize_app(cred)


class FirebaseScoreRepository(ScoreRepository):
    is_mock = False

    def __init__(self) -> None:
        _init_firebase()
        self._db = firestore.client()

    def save_game(self, record: GameRecord) -> int:
        user_ref = self._db.collection("users").document(record.user_id)
        game_ref = user_ref.collection("games").document(record.id)

        transaction = self._db.transaction()

        @firestore.transactional
        def _update(tx) -> int:
            snapshot = user_ref.get(transaction=tx)
            current = (snapshot.to_dict() or {}).get("total_points", 0)
            new_total = current + record.points
            tx.set(user_ref, {"total_points": new_total}, merge=True)
            tx.set(game_ref, record.model_dump(mode="json"))
            return new_total

        return _update(transaction)

    def get_history(self, user_id: str, limit: int = 50) -> list[GameRecord]:
        docs = (
            self._db.collection("users")
            .document(user_id)
            .collection("games")
            .order_by("played_at", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )
        return [GameRecord(**d.to_dict()) for d in docs]

    def get_leaderboard(self, limit: int = 10) -> list[LeaderboardEntry]:
        docs = (
            self._db.collection("users")
            .order_by("total_points", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )
        return [
            LeaderboardEntry(
                rank=i + 1,
                user_id=d.id,
                total_points=(d.to_dict() or {}).get("total_points", 0),
            )
            for i, d in enumerate(docs)
        ]

    def get_user_total(self, user_id: str) -> int:
        snap = self._db.collection("users").document(user_id).get()
        return (snap.to_dict() or {}).get("total_points", 0) if snap.exists else 0