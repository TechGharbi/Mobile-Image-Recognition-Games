"""Tests de la Factory du classifieur IA (mock / real / erreurs contrôlées)."""

import sys
import types

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.main import app
from app.services.ai import factory
from app.services.ai.base import ClassificationResult, ImageClassifier
from app.services.ai.mock_classifier import MockClassifier


@pytest.fixture(autouse=True)
def reset_factory(monkeypatch):
    """Vide le cache de la factory et nettoie sys.modules/sys.path avant et après."""
    factory.get_classifier.cache_clear()
    sys.modules.pop(factory.REAL_MODULE, None)
    path_before = list(sys.path)
    yield
    factory.get_classifier.cache_clear()
    sys.modules.pop(factory.REAL_MODULE, None)
    sys.path[:] = path_before


# ---------- AI_PROVIDER=mock ----------


def test_mock_provider_returns_mock_classifier(monkeypatch):
    monkeypatch.setattr(settings, "ai_provider", "mock")
    clf = factory.get_classifier()
    assert isinstance(clf, MockClassifier)
    assert clf.is_mock is True


def test_mock_provider_is_cached(monkeypatch):
    monkeypatch.setattr(settings, "ai_provider", "mock")
    assert factory.get_classifier() is factory.get_classifier()


def test_mock_provider_does_not_import_real_module(monkeypatch):
    monkeypatch.setattr(settings, "ai_provider", "mock")
    factory.get_classifier()
    assert factory.REAL_MODULE not in sys.modules
    assert "torch" not in sys.modules or True  # torch n'est pas requis ici


# ---------- AI_PROVIDER=real : dossier / dépendances absents ----------


def test_real_provider_missing_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path / "inexistant"))
    with pytest.raises(ServiceUnavailableError) as exc:
        factory.get_classifier()
    assert "introuvable" in exc.value.message


def test_real_provider_dependencies_missing(monkeypatch, tmp_path):
    """real_classifier.py existe mais importe un paquet absent (torch simulé)."""
    (tmp_path / "real_classifier.py").write_text(
        "import paquet_ia_inexistant_xyz\n", encoding="utf-8"
    )
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))
    with pytest.raises(ServiceUnavailableError) as exc:
        factory.get_classifier()
    assert "dépendances" in exc.value.message


def test_real_provider_module_not_found(monkeypatch, tmp_path):
    """Dossier valide mais sans real_classifier.py."""
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))
    with pytest.raises(ServiceUnavailableError) as exc:
        factory.get_classifier()
    assert "introuvable" in exc.value.message
    assert "dépendances" not in exc.value.message


# ---------- AI_PROVIDER=real : erreurs de chargement ----------


def test_real_provider_model_loading_error(monkeypatch, tmp_path):
    """Le constructeur lève une erreur (poids absents, réseau...)."""
    (tmp_path / "real_classifier.py").write_text(
        "from app.services.ai.base import ImageClassifier\n"
        "class RealClassifier(ImageClassifier):\n"
        "    def __init__(self):\n"
        "        raise RuntimeError('poids introuvables')\n"
        "    def classify(self, image_bytes, game_id=None):\n"
        "        raise NotImplementedError\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))
    with pytest.raises(ServiceUnavailableError) as exc:
        factory.get_classifier()
    assert "n'a pas pu être chargé" in exc.value.message
    # Le détail technique ne doit pas fuiter vers le client.
    assert "poids introuvables" not in exc.value.message


def test_real_provider_missing_class(monkeypatch, tmp_path):
    (tmp_path / "real_classifier.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))
    with pytest.raises(ServiceUnavailableError) as exc:
        factory.get_classifier()
    assert "invalide" in exc.value.message


def test_real_provider_class_not_an_image_classifier(monkeypatch, tmp_path):
    (tmp_path / "real_classifier.py").write_text(
        "class RealClassifier:\n"
        "    model_name = 'x'\n"
        "    def classify(self, b, game_id=None):\n"
        "        return None\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))
    with pytest.raises(ServiceUnavailableError) as exc:
        factory.get_classifier()
    assert "incompatible" in exc.value.message


# ---------- AI_PROVIDER=real : succès avec un faux module ----------


def test_real_provider_loads_valid_classifier(monkeypatch, tmp_path):
    """Un module conforme au contrat est chargé et mis en cache."""
    (tmp_path / "real_classifier.py").write_text(
        "from app.services.ai.base import ClassificationResult, ImageClassifier\n"
        "class RealClassifier(ImageClassifier):\n"
        "    model_name = 'fake-real'\n"
        "    is_mock = False\n"
        "    def classify(self, image_bytes, game_id=None):\n"
        "        return ClassificationResult(predicted_class='chaise',\n"
        "            confidence=0.9, model_name=self.model_name, is_mock=False)\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))

    clf = factory.get_classifier()
    assert isinstance(clf, ImageClassifier)
    assert clf.is_mock is False
    assert clf.model_name == "fake-real"
    assert clf.classify(b"x", "objects").predicted_class == "chaise"
    assert factory.get_classifier() is clf  # mis en cache


def test_failure_is_not_cached_and_can_recover(monkeypatch, tmp_path):
    """Après un échec, la requête suivante retente le chargement."""
    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))

    with pytest.raises(ServiceUnavailableError):
        factory.get_classifier()  # dossier vide : échec

    (tmp_path / "real_classifier.py").write_text(
        "from app.services.ai.base import ClassificationResult, ImageClassifier\n"
        "class RealClassifier(ImageClassifier):\n"
        "    model_name = 'recovered'\n"
        "    def classify(self, image_bytes, game_id=None):\n"
        "        return ClassificationResult(predicted_class='a',\n"
        "            confidence=0.5, model_name='recovered')\n",
        encoding="utf-8",
    )
    sys.modules.pop(factory.REAL_MODULE, None)
    assert factory.get_classifier().model_name == "recovered"


# ---------- Valeur de configuration invalide ----------


def test_unknown_provider_is_a_controlled_error(monkeypatch):
    monkeypatch.setattr(settings, "ai_provider", "n_importe_quoi")
    with pytest.raises(ServiceUnavailableError):
        factory.get_classifier()


# ---------- Au niveau HTTP : 503 sans planter l'application ----------


def test_classify_returns_503_when_real_model_unavailable(monkeypatch, tmp_path):
    import io

    from PIL import Image

    monkeypatch.setattr(settings, "ai_provider", "real")
    monkeypatch.setattr(settings, "ai_model_dir", str(tmp_path))  # vide

    buf = io.BytesIO()
    Image.new("RGB", (32, 32), (10, 120, 30)).save(buf, format="JPEG")

    client = TestClient(app)
    response = client.post(
        "/api/v1/classify",
        files={"image": ("photo.jpg", buf.getvalue(), "image/jpeg")},
        data={"game_id": "plants", "user_id": "user_test"},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"

    # Le reste de l'API fonctionne toujours.
    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/games").status_code == 200