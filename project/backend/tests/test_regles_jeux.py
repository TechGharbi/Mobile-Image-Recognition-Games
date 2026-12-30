"""Tests des règles des jeux (Membre 7)."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.services.game_service import get_game_service

VRAIS_JEUX = Path(__file__).resolve().parent.parent / "app" / "data" / "games.json"


@pytest.fixture(autouse=True)
def utiliser_les_vrais_jeux(isolate_test_environment, monkeypatch):
    """
    Utilise le vrai games.json uniquement pour les tests M7.
    La fixture commune isole d'abord l'environnement.
    """
    monkeypatch.setattr(settings, "games_file", str(VRAIS_JEUX))
    get_game_service.cache_clear()

    yield

    get_game_service.cache_clear()

client = TestClient(app)
JEUX = {"plants": ("rose", 10), "objects": ("chaise", 10), "traffic_signs": ("stop", 15)}


def valider(jeu, classe, confiance, tentative=1):
    reponse = client.post("/api/v1/validate", json={
        "game_id": jeu, "user_id": "test_m7",
        "target_id": f"{jeu}_{JEUX[jeu][0]}",
        "predicted_class": classe, "confidence": confiance,
        "attempt_number": tentative,
    })
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


@pytest.mark.parametrize("jeu", JEUX)
@pytest.mark.parametrize("confiance, raison", [
    (0.9, "correct"), (0.5, "correct"), (0.45, "low_confidence"),
])
def test_seuil_et_points(jeu, confiance, raison):
    classe, points = JEUX[jeu]
    resultat = valider(jeu, classe, confiance)
    assert resultat["reason"] == raison
    assert resultat["points_awarded"] == (points if raison == "correct" else 0)


@pytest.mark.parametrize("jeu", JEUX)
def test_image_hors_sujet_sans_points(jeu):
    # Comportement actuel du backend : "autre" est traité comme une mauvaise classe.
    resultat = valider(jeu, "autre", 0.9)
    assert resultat["reason"] == "wrong_class"
    assert resultat["points_awarded"] == 0


@pytest.mark.parametrize("jeu", JEUX)
def test_quatrieme_tentative_refusee(jeu):
    resultat = valider(jeu, JEUX[jeu][0], 0.9, tentative=4)
    assert resultat["reason"] == "max_attempts_reached"
    assert resultat["points_awarded"] == 0
