"""Regroupe tous les routers de la version 1 de l'API."""

from fastapi import APIRouter

from app.api.v1.endpoints import health

api_router = APIRouter()

# /health est exposé à la racine du préfixe (voir main.py).
# Les autres routers (games, classify, validate, results) seront
# ajoutés aux étapes suivantes.
api_router.include_router(health.router)