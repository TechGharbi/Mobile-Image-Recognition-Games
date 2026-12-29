"""Endpoint de classification d'une image."""

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.api.deps import (
    get_current_user,
    get_game_service,
    verify_user_id,
)
from app.schemas.classification import (
    ClassificationData,
    ClassifyResponse,
    ImageInfo,
    PredictionItem,
)
from app.schemas.common import ErrorResponse
from app.services.ai.base import ImageClassifier
from app.services.ai.factory import get_classifier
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
        503: {"model": ErrorResponse, "description": "Modèle IA indisponible"},
    },
    summary="Classifier une image",
)
async def classify(
    image: UploadFile = File(..., description="Photo prise avec la caméra"),
    game_id: str = Form(..., min_length=1, description="Identifiant du jeu"),
    user_id: str = Form(..., min_length=1, description="Identifiant de l'utilisateur"),
    classifier: ImageClassifier = Depends(get_classifier),
    current_user: dict | None = Depends(get_current_user),
) -> ClassifyResponse:
    """
    Reçoit une image, la valide en mémoire puis la fait classifier.

    Si `mock` vaut `true`, la classification est **SIMULÉE** : aucun vrai
    modèle IA n'a été utilisé.
    """
    verify_user_id(user_id, current_user)
    get_game_service().get_game(game_id)  # lève NotFoundError si inconnu

    validated = await read_and_validate_image(image)

    # Inférence potentiellement lourde : hors de la boucle asynchrone.
    result = await run_in_threadpool(
        classifier.classify, validated.content, game_id
    )

    return ClassifyResponse(
        status="classified",
        game_id=game_id,
        user_id=user_id,
        image=ImageInfo(
            content_type=validated.content_type,
            width=validated.width,
            height=validated.height,
            size_bytes=validated.size_bytes,
        ),
        classification=ClassificationData(
            predicted_class=result.predicted_class,
            confidence=result.confidence,
            alternatives=[
                PredictionItem(label=a.label, confidence=a.confidence)
                for a in result.alternatives
            ],
            model_name=result.model_name,
        ),
        mock=result.is_mock,
    )