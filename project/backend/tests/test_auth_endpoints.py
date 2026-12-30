"""Tests HTTP de protection des endpoints par Firebase Authentication."""

import io
from uuid import uuid4
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.core.config import settings
from app.api import deps

client = TestClient(app)

CLASSIFY_URL = "/api/v1/classify"
VALIDATE_URL = "/api/v1/validate"
RESULTS_URL = "/api/v1/results"

TOKEN = "test-firebase-token"
AUTH_UID = "user_test"
OTHER_UID = "another_user"


def make_image():
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), color=(30, 160, 60)).save(
        buffer, format="JPEG"
    )
    return buffer.getvalue()


def classify_request(user_id=AUTH_UID, headers=None):
    files = {
        "image": ("photo.jpg", make_image(), "image/jpeg")
    }
    data = {
        "game_id": "plants",
        "user_id": user_id,
    }
    return client.post(
        CLASSIFY_URL,
        files=files,
        data=data,
        headers=headers,
    )


def validate_request(user_id=AUTH_UID, headers=None):
    payload = {
        "game_id": "plants",
        "user_id": user_id,
        "target_id": "plants_01",
        "predicted_class": "PLACEHOLDER_plant_1",
        "confidence": 0.9,
        "attempt_number": 1,
    }
    return client.post(
        VALIDATE_URL,
        json=payload,
        headers=headers,
    )


def results_request(user_id=AUTH_UID, headers=None):
    payload = {
        "game_session_id": uuid4().hex,
        "game_id": "plants",
        "user_id": user_id,
        "target_id": "plants_01",
        "attempts": 1,
        "is_success": True,
    }
    return client.post(
        RESULTS_URL,
        json=payload,
        headers=headers,
    )


@pytest.fixture
def auth_enabled(monkeypatch):
    monkeypatch.setattr(settings, "require_auth", True)

    # Simule un Firebase ID Token valide.
    monkeypatch.setattr(
        deps,
        "verify_firebase_token",
        lambda token: {"uid": AUTH_UID, "email": "test@example.com"},
    )


@pytest.mark.parametrize(
    "request_function",
    [
        classify_request,
        validate_request,
        results_request,
    ],
    ids=["classify", "validate", "results"],
)
def test_protected_endpoint_without_token_returns_401(
    auth_enabled, request_function
):
    response = request_function()

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


@pytest.mark.parametrize(
    "request_function",
    [
        classify_request,
        validate_request,
        results_request,
    ],
    ids=["classify", "validate", "results"],
)
def test_protected_endpoint_with_different_uid_returns_403(
    auth_enabled, request_function
):
    headers = {"Authorization": f"Bearer {TOKEN}"}

    response = request_function(
        user_id=OTHER_UID,
        headers=headers,
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


@pytest.mark.parametrize(
    "request_function",
    [
        classify_request,
        validate_request,
        results_request,
    ],
    ids=["classify", "validate", "results"],
)
def test_protected_endpoint_with_matching_uid_is_allowed(
    auth_enabled, request_function
):
    headers = {"Authorization": f"Bearer {TOKEN}"}

    response = request_function(
        user_id=AUTH_UID,
        headers=headers,
    )

    assert response.status_code == 200