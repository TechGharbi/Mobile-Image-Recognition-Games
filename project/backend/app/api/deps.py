"""Dépendances injectables FastAPI."""

from typing import Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.services.auth.auth_service import verify_firebase_token
from app.services.game_service import GameService, get_game_service

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> dict[str, Any] | None:
    """Retourne l'utilisateur Firebase authentifié si auth est activé."""

    # Mode développement : pas d'authentification obligatoire.
    if not settings.require_auth:
        return None

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Authentification Bearer requise.")

    return verify_firebase_token(credentials.credentials)


def verify_user_id(
    requested_user_id: str,
    current_user: dict[str, Any] | None,
) -> None:
    """Vérifie que le user_id demandé correspond au token Firebase."""

    if current_user is None:
        return

    authenticated_uid = current_user["uid"]

    if requested_user_id != authenticated_uid:
        from app.core.exceptions import ForbiddenError

        raise ForbiddenError(
            "Le user_id ne correspond pas à l'utilisateur authentifié."
        )


__all__ = [
    "GameService",
    "get_game_service",
    "get_current_user",
    "verify_user_id",
]