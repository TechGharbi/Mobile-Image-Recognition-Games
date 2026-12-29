
"""
Implementation Firestore du stockage des scores.

Chaque session est enregistrée avec son game_session_id comme
identifiant de document pour empêcher les doubles comptabilisations.
"""
import os
import logging

import firebase_admin
from firebase_admin import credentials, firestore
from google.auth.credentials import AnonymousCredentials
from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.services.firebase.base import (
    GameRecord,
    LeaderboardEntry,
    ScoreRepository,
)

logger = logging.getLogger(__name__)


def initialize_firebase() -> None:
    """Initialise Firebase Admin pour Emulator ou Production."""
    if firebase_admin._apps:
        return

    emulator_host = os.getenv("FIRESTORE_EMULATOR_HOST")

    if emulator_host:
        # Mode local : aucun fichier Service Account nécessaire.
        project_id = (
            settings.firebase_project_id
            or os.getenv("GCLOUD_PROJECT")
            or "demo-mobile-games"
        )

        firebase_admin.initialize_app(
            credential=AnonymousCredentials(),
            options={"projectId": project_id},
        )

        logger.info(
            "Firebase Admin initialisé avec Firestore Emulator: %s",
            emulator_host,
        )
        return

    # Mode production : authentification obligatoire.
    if not settings.firebase_credentials_path:
        raise ServiceUnavailableError(
            "FIREBASE_CREDENTIALS_PATH n'est pas défini dans le fichier .env."
        )

    cred = credentials.Certificate(settings.firebase_credentials_path)

    options = {}
    if settings.firebase_project_id:
        options["projectId"] = settings.firebase_project_id

    firebase_admin.initialize_app(cred, options=options)


class FirebaseScoreRepository(ScoreRepository):
    is_mock = False

    def __init__(self) -> None:
        initialize_firebase()
        self._db = firestore.client()

    def get_game_by_session(
        self,
        user_id: str,
        game_session_id: str,
    ) -> GameRecord | None:
        """Récupère une session à partir de son identifiant."""
        game_ref = (
            self._db.collection("users")
            .document(user_id)
            .collection("games")
            .document(game_session_id)
        )

        snapshot = game_ref.get()

        if not snapshot.exists:
            return None

        return GameRecord(**snapshot.to_dict())

    def save_game(self, record: GameRecord) -> int:
        """
        Enregistre une session et ajoute ses points une seule fois.

        La vérification du document et la mise à jour du total
        sont réalisées dans une même transaction Firestore.
        """
        user_ref = self._db.collection("users").document(record.user_id)

        game_ref = (
            user_ref.collection("games")
            .document(record.game_session_id)
        )

        transaction = self._db.transaction()

        @firestore.transactional
        def _update(tx) -> int:
            # Toutes les lectures doivent précéder les écritures.
            game_snapshot = game_ref.get(transaction=tx)
            user_snapshot = user_ref.get(transaction=tx)

            user_data = user_snapshot.to_dict() or {}
            current_total = user_data.get("total_points", 0)

            # Session déjà enregistrée : aucune nouvelle addition.
            if game_snapshot.exists:
                return current_total

            new_total = current_total + record.points

            tx.set(
                user_ref,
                {"total_points": new_total},
                merge=True,
            )

            tx.set(
                game_ref,
                record.model_dump(mode="python"),
            )

            return new_total

        return _update(transaction)

    def get_history(
        self,
        user_id: str,
        limit: int = 50,
    ) -> list[GameRecord]:
        docs = (
            self._db.collection("users")
            .document(user_id)
            .collection("games")
            .order_by(
                "played_at",
                direction=firestore.Query.DESCENDING,
            )
            .limit(limit)
            .stream()
        )

        return [GameRecord(**doc.to_dict()) for doc in docs]

    def get_leaderboard(
        self,
        limit: int = 10,
    ) -> list[LeaderboardEntry]:
        docs = (
            self._db.collection("users")
            .order_by(
                "total_points",
                direction=firestore.Query.DESCENDING,
            )
            .limit(limit)
            .stream()
        )

        return [
            LeaderboardEntry(
                rank=index + 1,
                user_id=doc.id,
                total_points=(doc.to_dict() or {}).get("total_points", 0),
            )
            for index, doc in enumerate(docs)
        ]

    def get_user_total(self, user_id: str) -> int:
        snapshot = (
            self._db.collection("users")
            .document(user_id)
            .get()
        )

        if not snapshot.exists:
            return 0

        return (snapshot.to_dict() or {}).get("total_points", 0)
