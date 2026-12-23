"""
Interface du service de classification IA.

C'est le CONTRAT entre le Backend (Membre 4) et le modèle (Membre 5).
Le Membre 5 doit fournir une classe qui hérite de ImageClassifier et
implémente classify().
"""

from abc import ABC, abstractmethod

from pydantic import BaseModel, Field


class ClassPrediction(BaseModel):
    """Une classe prédite avec son score."""

    label: str = Field(..., description="Nom EXACT de la classe du modèle")
    confidence: float = Field(..., ge=0.0, le=1.0)


class ClassificationResult(BaseModel):
    """Résultat d'une classification."""

    predicted_class: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    alternatives: list[ClassPrediction] = Field(
        default_factory=list,
        description="Autres classes probables, si le modèle les fournit (triées par confiance décroissante)",
    )
    model_name: str = Field(..., description="Nom du modèle utilisé")
    is_mock: bool = Field(
        False, description="True = résultat SIMULÉ, pas une vraie prédiction"
    )


class ImageClassifier(ABC):
    """Interface commune à tous les classifieurs d'images."""

    #: Nom du modèle, renvoyé dans les réponses.
    model_name: str = "unknown"
    #: True pour les implémentations simulées.
    is_mock: bool = False

    @abstractmethod
    def classify(
        self, image_bytes: bytes, game_id: str | None = None
    ) -> ClassificationResult:
        """
        Classifie une image.

        Args:
            image_bytes: contenu de l'image (JPEG, PNG ou WebP), en mémoire.
            game_id: identifiant OPTIONNEL du jeu en cours (ex. "plants").
                Si fourni, le modèle peut restreindre sa classification aux
                classes de ce jeu (plus précis). Si None, classification
                sur l'ensemble des classes connues.

        Returns:
            ClassificationResult avec la classe prédite, la confiance
            (entre 0 et 1) et d'éventuelles classes alternatives.

        Remarque : cette méthode est SYNCHRONE et peut être lourde en CPU.
        Le Backend l'appelle hors de la boucle asynchrone.
        """
        raise NotImplementedError