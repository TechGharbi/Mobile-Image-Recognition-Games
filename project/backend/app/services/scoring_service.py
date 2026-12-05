"""Calcul des points d'une partie."""

from app.schemas.game import Game


def compute_points(game: Game, is_correct: bool) -> int:
    """Points gagnés pour une tentative : ceux du jeu si correct, sinon 0."""
    return game.points_per_correct if is_correct else 0