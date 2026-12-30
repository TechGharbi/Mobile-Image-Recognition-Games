"""Tests for Firebase Authentication."""

import pytest

from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import get_current_user, verify_user_id
from app.core.config import settings
from app.core.exceptions import UnauthorizedError, ForbiddenError
from app.services.auth import auth_service


def test_auth_disabled_without_token(monkeypatch):
    monkeypatch.setattr(settings, "require_auth", False)

    result = get_current_user(credentials=None)

    assert result is None


def test_auth_required_without_token(monkeypatch):
    monkeypatch.setattr(settings, "require_auth", True)

    with pytest.raises(UnauthorizedError):
        get_current_user(credentials=None)


def test_valid_firebase_token(monkeypatch):
    monkeypatch.setattr(
        auth_service,
        "initialize_firebase",
        lambda: None,
    )

    monkeypatch.setattr(
        auth_service.auth,
        "verify_id_token",
        lambda token: {
            "uid": "user_123",
            "email": "test@example.com",
        },
    )

    result = auth_service.verify_firebase_token("valid-token")

    assert result["uid"] == "user_123"
    assert result["email"] == "test@example.com"


def test_invalid_firebase_token(monkeypatch):
    monkeypatch.setattr(
        auth_service,
        "initialize_firebase",
        lambda: None,
    )

    def reject_token(token):
        raise ValueError("Invalid token")

    monkeypatch.setattr(
        auth_service.auth,
        "verify_id_token",
        reject_token,
    )

    with pytest.raises(UnauthorizedError):
        auth_service.verify_firebase_token("invalid-token")


def test_matching_user_id():
    current_user = {"uid": "user_123"}

    verify_user_id("user_123", current_user)


def test_different_user_id():
    current_user = {"uid": "user_123"}

    with pytest.raises(ForbiddenError):
        verify_user_id("user_456", current_user)