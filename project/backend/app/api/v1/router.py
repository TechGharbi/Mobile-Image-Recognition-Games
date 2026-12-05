"""Regroupe tous les routers de la version 1 de l'API."""

from fastapi import APIRouter

from app.api.v1.endpoints import games, health

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(games.router)
# classify, validate et results seront ajoutés aux étapes suivantes.