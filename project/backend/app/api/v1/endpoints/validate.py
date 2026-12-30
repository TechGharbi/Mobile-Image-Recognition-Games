"""Endpoint de validation d'une réponse."""

from fastapi import APIRouter, Depends

from app.api.deps import (
    GameService,
    get_current_user,
    get_game_service,
    verify_user_id,
)
from app.schemas.common import ErrorResponse
from app.schemas.validation import ValidateRequest, ValidateResponse
from app.services.validation_service import validate_answer

router = APIRouter(tags=["Validation"])


@router.post(
    "/validate",
    response_model=ValidateResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Jeu ou cible introuvable"},
        422: {"model": ErrorResponse, "description": "Données invalides"},
    },
    summary="Valider une réponse par rapport à l'objectif du jeu",
)
async def validate(
    body: ValidateRequest,
    service: GameService = Depends(get_game_service),
    current_user: dict | None = Depends(get_current_user),
) -> ValidateResponse:
    """
    Compare la classe prédite avec la cible du jeu et le seuil de confiance.

    N'enregistre **aucun score** : l'enregistrement se fait via `/results`.
    `mock: true` signifie que la cible est un PLACEHOLDER.
    """
    verify_user_id(body.user_id, current_user)
    game = service.get_game(body.game_id)
    return validate_answer(game, body)