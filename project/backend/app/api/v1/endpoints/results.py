
"""Endpoint d'enregistrement du résultat d'une partie."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.deps import (
    GameService,
    get_current_user,
    get_game_service,
    verify_user_id,
)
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
        409: {"model": ErrorResponse, "description": "Identifiant de session déjà utilisé avec des données différentes"},
        422: {"model": ErrorResponse, "description": "Données invalides"},
        503: {"model": ErrorResponse, "description": "Stockage indisponible"},
    },
    summary="Enregistrer le résultat d'une partie",
)
async def save_result(
    body: ResultRequest,
    games: GameService = Depends(get_game_service),
    repo: ScoreRepository = Depends(get_score_repository),
    current_user: dict | None = Depends(get_current_user),
) -> ResultResponse:
    """Enregistre une partie sans compter deux fois la même session."""

    verify_user_id(body.user_id, current_user)
    game = games.get_game(body.game_id)

    if not any(t.id == body.target_id for t in game.targets):
        raise NotFoundError(
            f"Cible '{body.target_id}' introuvable dans le jeu '{game.id}'."
        )

    attempts = min(body.attempts, game.max_attempts)
    points = compute_points(game, body.is_success)

    existing = repo.get_game_by_session(
        body.user_id,
        body.game_session_id,
    )

    if existing is not None:
        same_request = (
            existing.game_id == game.id
            and existing.target_id == body.target_id
            and existing.attempts == attempts
            and existing.is_success == body.is_success
        )

        if not same_request:
            return JSONResponse(
                status_code=409,
                content={
                    "error": {
                        "code": "SESSION_CONFLICT",
                        "message": "Cette session existe déjà avec des données différentes.",
                    }
                },
            )

        return ResultResponse(
            result_id=existing.id,
            game_id=existing.game_id,
            user_id=existing.user_id,
            attempts=existing.attempts,
            is_success=existing.is_success,
            points_awarded=existing.points,
            total_points=repo.get_user_total(body.user_id),
            played_at=existing.played_at,
            mock=repo.is_mock,
        )

    record = GameRecord(
        id=body.game_session_id,
        game_session_id=body.game_session_id,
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

    # Relire le record permet de gérer une insertion concurrente.
    saved_record = repo.get_game_by_session(
        body.user_id,
        body.game_session_id,
    )

    if saved_record is None:
        raise RuntimeError("Le résultat enregistré est introuvable.")

    same_request = (
        saved_record.game_id == game.id
        and saved_record.target_id == body.target_id
        and saved_record.attempts == attempts
        and saved_record.is_success == body.is_success
    )

    if not same_request:
        return JSONResponse(
            status_code=409,
            content={
                "error": {
                    "code": "SESSION_CONFLICT",
                    "message": (
                        "Cette session existe déjà avec des données différentes."
                    ),
                }
            },
        )

    return ResultResponse(
        result_id=saved_record.id,
        game_id=saved_record.game_id,
        user_id=saved_record.user_id,
        attempts=saved_record.attempts,
        is_success=saved_record.is_success,
        points_awarded=saved_record.points,
        total_points=total,
        played_at=saved_record.played_at,
        mock=repo.is_mock,
    )
