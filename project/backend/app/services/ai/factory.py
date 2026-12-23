"""
Choix de l'implémentation du classifieur selon la configuration.

- AI_PROVIDER=mock : MockClassifier (simulé), aucune dépendance lourde.
- AI_PROVIDER=real : RealClassifier du Membre 5, chargé en IMPORT TARDIF.

Le chargement du vrai modèle n'a lieu qu'au premier appel de
get_classifier() (première requête /classify). Si torch/transformers
sont absents ou si le chargement échoue, une ServiceUnavailableError
(503) est levée : le reste de l'API (health, games, validate, results)
continue de fonctionner.
"""

import importlib
import logging
import sys
from functools import lru_cache

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.services.ai.base import ImageClassifier
from app.services.ai.mock_classifier import MockClassifier

logger = logging.getLogger(__name__)

REAL_MODULE = "real_classifier"
REAL_CLASS = "RealClassifier"


def _load_real_classifier() -> ImageClassifier:
    """Charge le RealClassifier du Membre 5 (import tardif, erreurs contrôlées)."""
    model_dir = settings.ai_model_path

    if not model_dir.is_dir():
        logger.error("Dossier du module IA introuvable : %s", model_dir)
        raise ServiceUnavailableError(
            "Le module IA est introuvable sur le serveur (AI_MODEL_DIR)."
        )

    model_dir_str = str(model_dir)
    if model_dir_str not in sys.path:
        sys.path.insert(0, model_dir_str)

    try:
        module = importlib.import_module(REAL_MODULE)
    except ModuleNotFoundError as exc:
        if exc.name == REAL_MODULE:
            # Le fichier real_classifier.py lui-même est absent du dossier.
            logger.error(
                "Module %s introuvable dans %s : %s", REAL_MODULE, model_dir, exc
            )
            raise ServiceUnavailableError(
                "Le module IA est introuvable sur le serveur."
            ) from exc
        # Un paquet tiers est absent (torch, transformers...).
        logger.error("Dépendance manquante pour le module IA : %s", exc)
        raise ServiceUnavailableError(
            "Les dépendances du modèle IA ne sont pas installées sur le serveur."
        ) from exc
    except ImportError as exc:
        # Autre erreur d'import (nom introuvable, DLL, version incompatible...) :
        # on garde l'erreur originale dans les logs sans la classer
        # comme "dépendance manquante".
        logger.exception(
            "Erreur d'importation du module IA (name=%r, path=%r) : %s",
            exc.name,
            exc.path,
            exc,
        )
        raise ServiceUnavailableError(
            "Le module IA n'a pas pu être importé."
        ) from exc
    except Exception as exc:  # erreur dans le code du module lui-même
        logger.exception("Erreur lors de l'import du module IA")
        raise ServiceUnavailableError(
            "Le module IA n'a pas pu être chargé."
        ) from exc

    classifier_cls = getattr(module, REAL_CLASS, None)
    if classifier_cls is None:
        logger.error("Classe %s absente du module %s", REAL_CLASS, REAL_MODULE)
        raise ServiceUnavailableError("Le module IA est invalide.")

    try:
        classifier = classifier_cls()  # charge les poids (warmup)
    except Exception as exc:  # poids absents, réseau, mémoire...
        logger.exception("Échec du chargement du modèle IA")
        raise ServiceUnavailableError(
            "Le modèle IA n'a pas pu être chargé. Réessayez plus tard."
        ) from exc

    if not isinstance(classifier, ImageClassifier):
        logger.error("%s n'hérite pas de ImageClassifier", REAL_CLASS)
        raise ServiceUnavailableError("Le module IA est incompatible.")

    logger.info("Classifieur réel chargé : %s", classifier.model_name)
    return classifier


@lru_cache
def get_classifier() -> ImageClassifier:
    """
    Retourne l'instance unique du classifieur.

    Les exceptions ne sont pas mises en cache par lru_cache : après un
    échec, la requête suivante retente le chargement.
    """
    provider = settings.ai_provider

    if provider == "mock":
        return MockClassifier()

    if provider == "real":
        return _load_real_classifier()

    logger.error("AI_PROVIDER inconnu : %r", provider)
    raise ServiceUnavailableError("Configuration du fournisseur IA invalide.")