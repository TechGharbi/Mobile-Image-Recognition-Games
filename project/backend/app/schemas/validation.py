"""Schémas de la validation d'une réponse."""

from typing import Optional

from pydantic import BaseModel, Field


class ValidateRequest(BaseModel):
    """Corps JSON de POST /validate."""

    game_id: str = Field(..., min_length=1, examples=["plants"])
    user_id: str = Field(..., min_length=1, examples=["user_test"])
    target_id: str = Field(..., min_length=1, examples=["plants_01"])
    predicted_class: str = Field(..., min_length=1, description="Classe renvoyée par /classify")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance renvoyée par /classify")
    attempt_number: int = Field(1, ge=1, description="Numéro de la tentative en cours")


class ValidateResponse(BaseModel):
    is_correct: bool
    reason: str = Field(
        ...,
        description="correct | wrong_class | low_confidence | max_attempts_reached",
    )
    points_awarded: int
    expected_display_name: Optional[str] = Field(
        None, description="Nom de la cible attendue (pour l'affichage)"
    )
    attempts_remaining: int
    mock: bool = Field(
        ...,
        description="True = la cible est un PLACEHOLDER, le résultat n'est pas fiable",
    )