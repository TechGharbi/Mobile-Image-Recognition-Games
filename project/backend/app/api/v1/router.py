"""Regroupe tous les routers de la version 1 de l'API."""

from fastapi import APIRouter

from app.api.v1.endpoints import classify, games, health, results, validate

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(games.router)
api_router.include_router(classify.router)
api_router.include_router(validate.router)
api_router.include_router(results.router)