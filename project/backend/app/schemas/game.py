"""Schémas Pydantic des jeux (contrat API avec Flutter)."""

from typing import Optional

from pydantic import BaseModel, Field


class Target(BaseModel):
    """Une cible à retrouver dans un jeu."""

    id: str = Field(..., examples=["plants_01"])
    display_name: str = Field(..., description="Nom affiché à l'utilisateur")
    model_class: str = Field(
        ..., description="Classe exacte attendue du modèle IA"
    )
    image_url: Optional[str] = Field(
        None, description="Image de référence affichée dans l'application"
    )
    is_placeholder: bool = Field(
        False, description="True = donnée provisoire, classe non définitive"
    )


class Game(BaseModel):
    """Informations complètes d'un jeu."""

    id: str = Field(..., examples=["plants"])
    name: str
    description: str
    category: str
    points_per_correct: int = Field(..., ge=0)
    max_attempts: int = Field(..., ge=1)
    min_confidence: float = Field(..., ge=0.0, le=1.0)
    is_active: bool = True
    targets: list[Target]


class GameSummary(BaseModel):
    """Version allégée d'un jeu pour la liste."""

    id: str
    name: str
    description: str
    category: str
    points_per_correct: int
    max_attempts: int
    targets_count: int


class GameListResponse(BaseModel):
    games: list[GameSummary]
    count: int


class GameDetailResponse(BaseModel):
    game: Game