"""Endpoint de réception d'une image à classifier."""

from fastapi import APIRouter, File, Form, UploadFile

from app.api.deps import get_game_service
from app.schemas.classification import ClassifyResponse, ImageInfo
from app.schemas.common import ErrorResponse
from app.utils.image_validation import read_and_validate_image

router = APIRouter(tags=["Classification"])


@router.post(
    "/classify",
    response_model=ClassifyResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Image absente, vide ou invalide"},
        404: {"model": ErrorResponse, "description": "Jeu introuvable"},
        413: {"model": ErrorResponse, "description": "Image trop volumineuse"},
        415: {"model": ErrorResponse, "description": "Format non supporté"},
        422: {"model": ErrorResponse, "description": "Champ manquant"},
    },
    summary="Envoyer une image à classifier",
)
async def classify(
    image: UploadFile = File(..., description="Photo prise avec la caméra"),
    game_id: str = Form(..., min_length=1, description="Identifiant du jeu"),
    user_id: str = Form(..., min_length=1, description="Identifiant de l'utilisateur"),
) -> ClassifyResponse:
    """
    Reçoit une image (multipart/form-data), la valide en mémoire et
    prépare sa classification.

    **Phase 1** : le modèle IA n'est pas encore branché. La réponse contient
    `classification: null` et `mock: true`. Aucune prédiction n'est simulée.
    """
    # Le jeu doit exister (lève NotFoundError sinon)
    get_game_service().get_game(game_id)

    validated = await read_and_validate_image(image)

    return ClassifyResponse(
        status="image_received",
        game_id=game_id,
        user_id=user_id,
        image=ImageInfo(
            content_type=validated.content_type,
            width=validated.width,
            height=validated.height,
            size_bytes=validated.size_bytes,
        ),
        classification=None,
        mock=True,
    )