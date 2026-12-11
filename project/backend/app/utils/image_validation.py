"""
Validation des images reçues, entièrement en mémoire.

Contrôles :
1. fichier présent et non vide,
2. type MIME déclaré autorisé,
3. taille maximale (lecture bornée : on ne charge jamais plus que la limite),
4. contenu réel : Pillow doit pouvoir ouvrir l'image, et son format réel
   doit être autorisé (le MIME déclaré par le client est falsifiable).
"""

import io
from dataclasses import dataclass

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError

from app.core.config import settings
from app.core.exceptions import (
    InvalidImageError,
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
)

# Correspondance format Pillow -> type MIME
_PIL_FORMAT_TO_MIME = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}

# Protection contre les "decompression bombs" (images minuscules en
# octets mais gigantesques en pixels).
MAX_IMAGE_PIXELS = 50_000_000
Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS


@dataclass
class ValidatedImage:
    """Image validée, prête à être transmise au service IA."""

    content: bytes
    content_type: str
    width: int
    height: int
    size_bytes: int
    filename: str | None


async def read_and_validate_image(file: UploadFile | None) -> ValidatedImage:
    """Lit et valide une image envoyée. Lève une AppException si invalide."""
    # 1. Présence du fichier
    if file is None or not file.filename:
        raise InvalidImageError("Aucun fichier image n'a été envoyé (champ 'image').")

    # 2. Type MIME déclaré
    declared_type = (file.content_type or "").lower()
    if declared_type not in settings.allowed_image_types:
        raise UnsupportedMediaTypeError(
            f"Type de fichier non supporté : '{declared_type or 'inconnu'}'.",
            details={"allowed_types": settings.allowed_image_types},
        )

    # 3. Lecture bornée : on lit au maximum limite + 1 octet
    max_bytes = settings.max_image_size_bytes
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise PayloadTooLargeError(
            f"Image trop volumineuse (maximum {settings.max_image_size_mb} Mo).",
            details={"max_size_mb": settings.max_image_size_mb},
        )
    if len(content) == 0:
        raise InvalidImageError("Le fichier image est vide.")

    # 4. Contenu réel via Pillow
    try:
        with Image.open(io.BytesIO(content)) as img:
            img.verify()  # détecte les fichiers corrompus ou tronqués
        # verify() rend l'objet inutilisable : on rouvre pour lire les infos.
        with Image.open(io.BytesIO(content)) as img:
            real_format = img.format
            width, height = img.size
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise InvalidImageError(
            "Le fichier n'est pas une image valide ou est corrompu."
        )

    real_type = _PIL_FORMAT_TO_MIME.get(real_format or "")
    if real_type is None or real_type not in settings.allowed_image_types:
        raise UnsupportedMediaTypeError(
            f"Format d'image non supporté : '{real_format}'.",
            details={"allowed_types": settings.allowed_image_types},
        )

    return ValidatedImage(
        content=content,
        content_type=real_type,
        width=width,
        height=height,
        size_bytes=len(content),
        filename=file.filename,
    )