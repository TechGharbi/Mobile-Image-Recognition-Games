"""Endpoints des jeux."""

from fastapi import APIRouter, Depends

from app.api.deps import GameService, get_game_service
from app.schemas.common import ErrorResponse
from app.schemas.game import GameDetailResponse, GameListResponse, GameSummary

router = APIRouter(prefix="/games", tags=["Games"])


@router.get(
    "",
    response_model=GameListResponse,
    summary="Lister les jeux disponibles",
)
async def list_games(
    service: GameService = Depends(get_game_service),
) -> GameListResponse:
    """Retourne les jeux actifs (version allégée)."""
    summaries = [
        GameSummary(
            id=g.id,
            name=g.name,
            description=g.description,
            category=g.category,
            points_per_correct=g.points_per_correct,
            max_attempts=g.max_attempts,
            targets_count=len(g.targets),
        )
        for g in service.list_games()
    ]
    return GameListResponse(games=summaries, count=len(summaries))


@router.get(
    "/{game_id}",
    response_model=GameDetailResponse,
    responses={404: {"model": ErrorResponse, "description": "Jeu introuvable"}},
    summary="Récupérer les informations d'un jeu",
)
async def get_game(
    game_id: str,
    service: GameService = Depends(get_game_service),
) -> GameDetailResponse:
    """Retourne un jeu complet, avec ses cibles."""
    return GameDetailResponse(game=service.get_game(game_id))