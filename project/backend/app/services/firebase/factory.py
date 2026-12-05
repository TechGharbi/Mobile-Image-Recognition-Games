"""Choix de l'implémentation du stockage selon la configuration."""

from functools import lru_cache

from app.core.config import settings
from app.services.firebase.base import ScoreRepository
from app.services.firebase.mock_repository import MockScoreRepository


@lru_cache
def get_score_repository() -> ScoreRepository:
    """Retourne l'instance unique du stockage."""
    if settings.storage_provider == "mock":
        return MockScoreRepository()

    # Import tardif : firebase_admin n'est chargé que si on l'utilise.
    from app.services.firebase.firebase_service import FirebaseScoreRepository

    return FirebaseScoreRepository()