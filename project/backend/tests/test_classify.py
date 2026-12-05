import io

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)
URL = "/api/v1/classify"


def make_image(fmt: str = "JPEG", size=(64, 64)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color=(30, 160, 60)).save(buffer, format=fmt)
    return buffer.getvalue()


def post(files=None, data=None):
    return client.post(URL, files=files, data=data)


FORM = {"game_id": "plants", "user_id": "user_test"}

def test_classify_ok():
    files = {"image": ("photo.jpg", make_image("JPEG"), "image/jpeg")}
    response = post(files=files, data=FORM)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "classified"
    assert body["mock"] is True  # classifieur simulé en Phase 1
    assert body["image"]["width"] == 64
    cls = body["classification"]
    assert cls["predicted_class"].startswith("PLACEHOLDER_")
    assert 0.0 <= cls["confidence"] <= 1.0
    assert cls["model_name"] == "mock-classifier"


def test_classify_png_ok():
    files = {"image": ("photo.png", make_image("PNG"), "image/png")}
    assert post(files=files, data=FORM).status_code == 200


def test_missing_file():
    response = post(data=FORM)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_missing_game_id():
    files = {"image": ("photo.jpg", make_image(), "image/jpeg")}
    response = post(files=files, data={"user_id": "user_test"})
    assert response.status_code == 422


def test_unknown_game():
    files = {"image": ("photo.jpg", make_image(), "image/jpeg")}
    response = post(files=files, data={"game_id": "inconnu", "user_id": "u"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_unsupported_type():
    files = {"image": ("note.txt", b"hello", "text/plain")}
    response = post(files=files, data=FORM)
    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"


def test_fake_image_content():
    # MIME déclaré "image/jpeg" mais contenu qui n'est pas une image.
    files = {"image": ("fake.jpg", b"ceci n'est pas une image", "image/jpeg")}
    response = post(files=files, data=FORM)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_IMAGE"


def test_empty_file():
    files = {"image": ("empty.jpg", b"", "image/jpeg")}
    response = post(files=files, data=FORM)
    assert response.status_code == 400


def test_image_too_large(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "max_image_size_mb", 0)  # limite = 0 octet
    files = {"image": ("photo.jpg", make_image(), "image/jpeg")}
    response = post(files=files, data=FORM)
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"