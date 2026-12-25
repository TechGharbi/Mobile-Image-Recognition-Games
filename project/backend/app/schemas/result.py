
"""Schémas de l'enregistrement d'un résultat de partie."""

from datetime import datetime

from pydantic import BaseModel, Field


class ResultRequest(BaseModel):
    """
    Corps JSON de POST /results.

    game_session_id identifie une session de jeu de manière unique.
    Les points sont toujours recalculés par le serveur.
    """

    game_session_id: str = Field(
        ...,
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9_-]+$",
        description="Identifiant unique de la session de jeu",
    )
    game_id: str = Field(..., min_length=1, examples=["plants"])
    user_id: str = Field(..., min_length=1, examples=["user_test"])
    target_id: str = Field(..., min_length=1, examples=["plants_01"])
    attempts: int = Field(..., ge=1, description="Nombre de tentatives utilisées")
    is_success: bool = Field(..., description="La cible a-t-elle été trouvée ?")


class ResultResponse(BaseModel):
    result_id: str
    game_id: str
    user_id: str
    attempts: int
    is_success: bool
    points_awarded: int
    total_points: int = Field(..., description="Nouveau total de l'utilisateur")
    played_at: datetime
    mock: bool = Field(
        ...,
        description="True = sauvegarde simulée en mémoire, rien n'est dans Firebase",
    )
