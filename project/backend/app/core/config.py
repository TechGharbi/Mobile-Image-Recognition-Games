"""
Configuration centralisée du Backend.

Les valeurs sont lues depuis les variables d'environnement et le
fichier ".env" (non versionné). Aucun secret ne doit être écrit ici.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres de l'application, validés par Pydantic."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---------- Application ----------
    app_name: str = "Mobile Image Recognition Games API"
    app_version: str = "0.1.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # ---------- CORS ----------
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8000",
    ]

    # ---------- Upload d'images ----------
    max_image_size_mb: int = 10
    allowed_image_types: list[str] = ["image/jpeg", "image/png", "image/webp"]

    # ---------- Fournisseurs de services ----------
    ai_provider: Literal["mock", "real"] = "mock"
    storage_provider: Literal["mock", "firebase"] = "mock"

    # ---------- Sécurité ----------
    require_auth: bool = False

    # ---------- Firebase ----------
    firebase_credentials_path: str = ""
    firebase_project_id: str = ""

    @property
    def max_image_size_bytes(self) -> int:
        """Taille maximale d'une image, en octets."""
        return self.max_image_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    """Retourne une instance unique (mise en cache) des paramètres."""
    return Settings()


settings = get_settings()