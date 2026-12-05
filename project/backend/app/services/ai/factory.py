"""Choix de l'implémentation du classifieur selon la configuration."""

import logging
from functools import lru_cache

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.services.ai.base import ImageClassifier
from app.services.ai.mock_classifier import MockClassifier

logger = logging.getLogger(__name__)


@lru_cache
def get_classifier() -> ImageClassifier:
    """Retourne l'instance unique du classifieur (chargée une seule fois)."""
    if settings.ai_provider == "mock":
        return MockClassifier()

    # --- Point d'intégration du Membre 5 ---------------------------------
    # Quand le modèle sera prêt :
    #   from app.services.ai.real_classifier import RealClassifier
    #   return RealClassifier()
    # ----------------------------------------------------------------------
    logger.error("AI_PROVIDER='real' mais aucun modèle n'est encore intégré.")
    raise ServiceUnavailableError(
        "Le modèle IA n'est pas encore intégré au serveur."
    )