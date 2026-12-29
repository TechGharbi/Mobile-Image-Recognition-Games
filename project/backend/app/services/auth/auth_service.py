"""Vérification des Firebase ID Tokens."""

from typing import Any

from firebase_admin import auth

from app.core.exceptions import UnauthorizedError
from app.services.firebase.firebase_service import initialize_firebase


def verify_firebase_token(token: str) -> dict[str, Any]:
    """Vérifie le token Firebase et retourne les informations utilisateur."""

    # Initialise Firebase Admin une seule fois.
    initialize_firebase()

    try:
        decoded_token = auth.verify_id_token(token)
    except Exception as exc:
        raise UnauthorizedError(
            "Token Firebase invalide ou expiré."
        ) from exc

    uid = decoded_token.get("uid")

    if not uid:
        raise UnauthorizedError("Token Firebase sans identifiant utilisateur.")

    return decoded_token