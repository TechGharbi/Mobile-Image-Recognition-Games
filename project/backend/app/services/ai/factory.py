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
import importlib.util
import importlib
import logging
import sys
from functools import lru_cache

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.services.ai.base import ImageClassifier
from app.services.ai.mock_classifier import MockClassifier

logger = logging.getLogger(__name__)

REAL_MODULE = "ai_model.real_classifier"
REAL_CLASS = "RealClassifier"



def _load_real_classifier() -> ImageClassifier:
    model_dir = settings.ai_model_path
    classifier_path = model_dir / "real_classifier.py"

    # 1. Vérifier le dossier du modèle
    if not model_dir.is_dir():
        raise ServiceUnavailableError(
            "Le dossier du modèle IA est introuvable sur le serveur."
        )

    # 2. Vérifier le fichier du classifieur
    if not classifier_path.is_file():
        raise ServiceUnavailableError(
            "Le module IA est introuvable sur le serveur."
        )

    # 3. Ajouter la racine du projet au chemin Python.
    # Nécessaire pour résoudre ai_model.ai_model en production.
    project_dir = str(model_dir.parent)

    if project_dir not in sys.path:
        sys.path.insert(0, project_dir)

    # 4. Charger real_classifier.py directement depuis son chemin.
    try:
        spec = importlib.util.spec_from_file_location(
            REAL_MODULE,
            classifier_path,
        )

        if spec is None or spec.loader is None:
            raise ServiceUnavailableError(
                "Le module IA est introuvable sur le serveur."
            )

        module = importlib.util.module_from_spec(spec)
        sys.modules[REAL_MODULE] = module

        try:
            spec.loader.exec_module(module)
        except Exception:
            sys.modules.pop(REAL_MODULE, None)
            raise

    except ModuleNotFoundError as exc:
        logger.exception("Dépendance manquante pour le module IA : %s", exc)
        raise ServiceUnavailableError(
            "Les dépendances du modèle IA ne sont pas installées sur le serveur."
        ) from exc

    except ImportError as exc:
        logger.exception("Erreur d'importation du module IA : %s", exc)
        raise ServiceUnavailableError(
            "Le module IA n'a pas pu être importé."
        ) from exc

    except ServiceUnavailableError:
        raise

    except Exception as exc:
        logger.exception("Erreur de chargement du module IA : %s", exc)
        raise ServiceUnavailableError(
            "Le module IA n'a pas pu être chargé."
        ) from exc

    # 5. Vérifier la présence de RealClassifier
    classifier_cls = getattr(module, REAL_CLASS, None)

    if classifier_cls is None:
        raise ServiceUnavailableError(
            "Le module IA est invalide."
        )

    # 6. Instancier le classifieur
    try:
        classifier = classifier_cls()
    except Exception as exc:
        logger.exception("Erreur de chargement du modèle IA : %s", exc)
        raise ServiceUnavailableError(
            "Le modèle IA n'a pas pu être chargé. Réessayez plus tard."
        ) from exc

    # 7. Vérifier le contrat ImageClassifier
    if not isinstance(classifier, ImageClassifier):
        raise ServiceUnavailableError(
            "Le module IA est incompatible."
        )

    logger.info(
        "Classifieur IA réel chargé : %s",
        classifier.model_name,
    )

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