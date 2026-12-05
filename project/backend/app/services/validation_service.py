"""Validation d'une réponse par rapport à l'objectif du jeu."""

from app.core.exceptions import NotFoundError
from app.schemas.game import Game
from app.schemas.validation import ValidateRequest, ValidateResponse
from app.services.scoring_service import compute_points


def _normalize(label: str) -> str:
    return label.strip().lower()


def validate_answer(game: Game, req: ValidateRequest) -> ValidateResponse:
    """Compare la classe prédite avec la cible du jeu."""
    target = next((t for t in game.targets if t.id == req.target_id), None)
    if target is None:
        raise NotFoundError(
            f"Cible '{req.target_id}' introuvable dans le jeu '{game.id}'."
        )

    attempts_remaining = max(game.max_attempts - req.attempt_number, 0)

    if req.attempt_number > game.max_attempts:
        return ValidateResponse(
            is_correct=False,
            reason="max_attempts_reached",
            points_awarded=0,
            expected_display_name=target.display_name,
            attempts_remaining=0,
            mock=target.is_placeholder,
        )

    same_class = _normalize(req.predicted_class) == _normalize(target.model_class)

    if not same_class:
        reason, is_correct = "wrong_class", False
    elif req.confidence < game.min_confidence:
        reason, is_correct = "low_confidence", False
    else:
        reason, is_correct = "correct", True

    return ValidateResponse(
        is_correct=is_correct,
        reason=reason,
        points_awarded=compute_points(game, is_correct),
        expected_display_name=target.display_name,
        attempts_remaining=attempts_remaining,
        mock=target.is_placeholder,
    )