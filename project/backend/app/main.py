"""
Point d'entrée de l'application FastAPI.

Lancement (depuis project\\backend, venv activé) :
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import health
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.utils.logging import setup_logging

setup_logging(settings.debug)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "API Backend du projet *Mobile Image Recognition Games* (M2 IV).\n\n"
            "**Phase 1** : les services de classification IA et Firebase "
            "peuvent être SIMULÉS (`mock`). Voir `/health`."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS : Flutter mobile (Android/iOS) n'est pas soumis au CORS ;
    # il sert surtout à Flutter Web, Swagger et aux outils de test.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    # Routes versionnées : /api/v1/...
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    # Raccourci /health à la racine (monitoring, tests rapides).
    app.include_router(health.router)

    return app


app = create_app()