"""Endpoint d'enregistrement du résultat d'une partie."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.api.deps import GameService, get_game_service
from app.core.exceptions import NotFoundError
from app.schemas.common import ErrorResponse
from app.schemas.result import ResultRequest, ResultResponse
from app.services.firebase.base import GameRecord, ScoreRepository
from app.services.firebase.factory import get_score_repository
from app.services.scoring_service import compute_points

router = APIRouter(tags=["Results"])


@router.post(
    "/results",
    response_model=ResultResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Jeu ou cible introuvable"},
        422: {"model": ErrorResponse, "description": "Données invalides"},
        503: {"model": ErrorResponse, "description": "Stockage indisponible"},
    },
    summary="Enregistrer le résultat d'une partie",
)
async def save_result(
    body: ResultRequest,
    games: GameService = Depends(get_game_service),
    repo: ScoreRepository = Depends(get_score_repository),
) -> ResultResponse:
    """
    Enregistre une partie et met à jour le total de l'utilisateur.

    Les points sont **recalculés par le serveur**. Si `mock` vaut `true`,
    la sauvegarde est **SIMULÉE** (mémoire du serveur, pas de Firebase).
    """
    game = games.get_game(body.game_id)
    if not any(t.id == body.target_id for t in game.targets):
        raise NotFoundError(
            f"Cible '{body.target_id}' introuvable dans le jeu '{game.id}'."
        )

    # Les tentatives ne peuvent pas dépasser le maximum du jeu.
    attempts = min(body.attempts, game.max_attempts)
    points = compute_points(game, body.is_success)

    record = GameRecord(
        id=uuid.uuid4().hex,
        user_id=body.user_id,
        game_id=game.id,
        game_name=game.name,
        target_id=body.target_id,
        attempts=attempts,
        is_success=body.is_success,
        points=points,
        played_at=datetime.now(timezone.utc),
    )
    total = repo.save_game(record)

    return ResultResponse(
        result_id=record.id,
        game_id=record.game_id,
        user_id=record.user_id,
        attempts=record.attempts,
        is_success=record.is_success,
        points_awarded=points,
        total_points=total,
        played_at=record.played_at,
        mock=repo.is_mock,
    )