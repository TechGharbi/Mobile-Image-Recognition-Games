"""Schémas de la classification d'image (contrat API avec Flutter)."""

from typing import Optional

from pydantic import BaseModel, Field


class ImageInfo(BaseModel):
    """Informations techniques sur l'image reçue."""

    content_type: str = Field(..., examples=["image/jpeg"])
    width: int
    height: int
    size_bytes: int


class ClassifyResponse(BaseModel):
    """
    Réponse de POST /classify.

    Phase 1 (étape 5) : le service IA n'est pas encore branché.
    `classification` vaut donc null et `status` vaut "image_received".
    """

    status: str = Field(
        ...,
        examples=["image_received"],
        description="'image_received' = image validée, classification non effectuée",
    )
    game_id: str
    user_id: str
    image: ImageInfo
    classification: Optional[dict] = Field(
        None,
        description="Résultat du modèle IA. null tant que le modèle n'est pas branché.",
    )
    mock: bool = Field(
        True, description="True = aucune vraie classification n'a été effectuée"
    )