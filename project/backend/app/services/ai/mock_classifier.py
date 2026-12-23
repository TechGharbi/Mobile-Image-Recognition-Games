"""
Classifieur SIMULÉ (Phase 1).

⚠️ Ce n'est PAS un vrai modèle. Il ne reconnaît rien : il choisit une
classe PLACEHOLDER de façon déterministe à partir du hash de l'image,
pour que le reste du Backend puisse être testé.
"""

import hashlib
import logging

from app.services.ai.base import (
    ClassificationResult,
    ClassPrediction,
    ImageClassifier,
)

logger = logging.getLogger(__name__)

_MOCK_CLASSES = [
    "PLACEHOLDER_plant_1",
    "PLACEHOLDER_plant_2",
    "PLACEHOLDER_object_1",
    "PLACEHOLDER_object_2",
]


class MockClassifier(ImageClassifier):
    model_name = "mock-classifier"
    is_mock = True

    def __init__(self) -> None:
        logger.warning(
            "MockClassifier actif : les classifications sont SIMULÉES, "
            "aucun vrai modèle IA n'est utilisé."
        )

    def classify(
        self, image_bytes: bytes, game_id: str | None = None
    ) -> ClassificationResult:
        # `game_id` est accepté pour respecter l'interface, mais IGNORÉ :
        # le mock ne restreint pas ses classes par jeu (comportement
        # inchangé par rapport à la Phase 1).
        digest = hashlib.sha256(image_bytes).digest()
        index = digest[0] % len(_MOCK_CLASSES)
        confidence = round(0.60 + (digest[1] / 255) * 0.35, 2)  # entre 0.60 et 0.95

        others = [c for i, c in enumerate(_MOCK_CLASSES) if i != index]
        alternatives = [
            ClassPrediction(label=others[0], confidence=round((1 - confidence) * 0.6, 2)),
            ClassPrediction(label=others[1], confidence=round((1 - confidence) * 0.3, 2)),
        ]

        return ClassificationResult(
            predicted_class=_MOCK_CLASSES[index],
            confidence=confidence,
            alternatives=alternatives,
            model_name=self.model_name,
            is_mock=True,
        )