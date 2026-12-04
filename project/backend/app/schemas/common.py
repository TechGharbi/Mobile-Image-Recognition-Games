"""Schémas communs réutilisés par plusieurs endpoints."""

from typing import Any, Optional

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str = Field(..., examples=["VALIDATION_ERROR"])
    message: str = Field(..., examples=["Données de requête invalides."])
    details: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Format unique de toutes les erreurs de l'API."""

    error: ErrorDetail


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    app_name: str
    version: str
    environment: str
    ai_provider: str = Field(..., description="'mock' = classification simulée")
    storage_provider: str = Field(..., description="'mock' = sauvegarde simulée")