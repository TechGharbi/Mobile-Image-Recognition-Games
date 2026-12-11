"""Endpoint de santé : vérifier que le serveur répond."""

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Vérifier l'état du serveur",
)
async def health() -> HealthResponse:
    """
    Retourne l'état du serveur et les modes des services.

    Si `ai_provider` ou `storage_provider` vaut `mock`, la classification
    ou la sauvegarde sont SIMULÉES (aucun vrai modèle / aucun Firebase).
    """
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        ai_provider=settings.ai_provider,
        storage_provider=settings.storage_provider,
    )