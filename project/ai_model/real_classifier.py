"""
Adaptateur IA conforme au contrat Backend (`project/docs/AI_INTERFACE.md`).

Fournit la classe `RealClassifier` heritant de `ImageClassifier`
(`app.services.ai.base.ImageClassifier`) pour branchement direct dans
`backend/app/services/ai/factory.py`.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

try:
    from app.services.ai.base import (
        ClassificationResult,
        ClassPrediction,
        ImageClassifier,
    )
except ImportError:
    from abc import ABC, abstractmethod

    class ClassPrediction(BaseModel):  # type: ignore[no-redef]
        label: str
        confidence: float = Field(..., ge=0.0, le=1.0)

    class ClassificationResult(BaseModel):  # type: ignore[no-redef]
        predicted_class: str
        confidence: float = Field(..., ge=0.0, le=1.0)
        alternatives: list[ClassPrediction] = Field(default_factory=list)
        model_name: str
        is_mock: bool = False

    class ImageClassifier(ABC):  # type: ignore[no-redef]
        model_name: str = "unknown"
        is_mock: bool = False

        @abstractmethod
        def classify(self, image_bytes: bytes) -> ClassificationResult:
            raise NotImplementedError


from ai_model.ai_model import MODEL_NAME, predict, warmup

class RealClassifier(ImageClassifier):
    """Classifieur reel base sur CLIP zero-shot (`openai/clip-vit-base-patch32`)."""

    model_name = MODEL_NAME
    is_mock = False

    def __init__(self) -> None:
        warmup()

    def classify(
        self, image_bytes: bytes, game_id: str | None = None
    ) -> ClassificationResult:
        """
        Classifie une image en memoire et retourne un `ClassificationResult`.

        Args:
            image_bytes: contenu de l'image (JPEG, PNG ou WebP).
            game_id: identifiant optionnel du jeu pour restreindre l'espace des classes.
        """
        predictions = predict(image_bytes, game=game_id, top_k=5)
        best = predictions[0]
        alternatives = [
            ClassPrediction(label=item["label"], confidence=item["score"])
            for item in predictions[1:]
        ]

        return ClassificationResult(
            predicted_class=best["label"],
            confidence=best["score"],
            alternatives=alternatives,
            model_name=self.model_name,
            is_mock=False,
        )
