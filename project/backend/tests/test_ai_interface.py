"""Tests de l'interface ImageClassifier et de la compatibilité du MockClassifier."""

import inspect

import pytest

from app.services.ai.base import (
    ClassificationResult,
    ClassPrediction,
    ImageClassifier,
)
from app.services.ai.mock_classifier import MockClassifier

IMAGE = b"contenu-image-factice"


def test_interface_signature_has_optional_game_id():
    params = inspect.signature(ImageClassifier.classify).parameters
    assert "game_id" in params
    assert params["game_id"].default is None


def test_interface_is_abstract():
    with pytest.raises(TypeError):
        ImageClassifier()  # type: ignore[abstract]


def test_mock_signature_matches_interface():
    params = inspect.signature(MockClassifier.classify).parameters
    assert "game_id" in params
    assert params["game_id"].default is None


def test_mock_works_without_game_id():
    result = MockClassifier().classify(IMAGE)
    assert isinstance(result, ClassificationResult)
    assert result.is_mock is True
    assert 0.0 <= result.confidence <= 1.0


def test_mock_works_with_game_id_positional_and_keyword():
    clf = MockClassifier()
    assert clf.classify(IMAGE, "plants").predicted_class
    assert clf.classify(IMAGE, game_id="objects").predicted_class


def test_mock_ignores_game_id():
    """Le mock garde un comportement identique avec ou sans game_id."""
    clf = MockClassifier()
    base = clf.classify(IMAGE)
    assert clf.classify(IMAGE, game_id="plants") == base
    assert clf.classify(IMAGE, game_id="objects") == base


def test_custom_classifier_without_game_id_param_is_still_a_subclass():
    """Un classifieur qui implémente la forme complète reste valide."""

    class Dummy(ImageClassifier):
        model_name = "dummy"

        def classify(self, image_bytes, game_id=None):
            return ClassificationResult(
                predicted_class="x",
                confidence=0.5,
                alternatives=[ClassPrediction(label="y", confidence=0.1)],
                model_name=self.model_name,
            )

    assert Dummy().classify(IMAGE).predicted_class == "x"