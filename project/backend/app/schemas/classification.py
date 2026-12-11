"""Schémas de la classification d'image (contrat API avec Flutter)."""

from pydantic import BaseModel, Field


class ImageInfo(BaseModel):
    """Informations techniques sur l'image reçue."""

    content_type: str = Field(..., examples=["image/jpeg"])
    width: int
    height: int
    size_bytes: int


class PredictionItem(BaseModel):
    label: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class ClassificationData(BaseModel):
    """Résultat de classification renvoyé à Flutter."""

    predicted_class: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    alternatives: list[PredictionItem] = []
    model_name: str


class ClassifyResponse(BaseModel):
    """Réponse de POST /classify."""

    status: str = Field(..., examples=["classified"])
    game_id: str
    user_id: str
    image: ImageInfo
    classification: ClassificationData
    mock: bool = Field(
        ...,
        description="True = classification SIMULÉE (aucun vrai modèle IA utilisé)",
    )