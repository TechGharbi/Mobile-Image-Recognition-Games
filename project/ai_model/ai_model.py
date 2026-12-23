"""
Module IA - Partie 3 : Reconnaissance et classification d'images (CLIP zero-shot).

Utilise un modele preentraine (`openai/clip-vit-base-patch32`) sans entrainement,
avec :
  - chargement paresseux (thread-safe) et priorite au cache local ;
  - precalcul et normalisation des embeddings textuels (prompt ensembling) ;
  - pretraitement des photos smartphone (orientation EXIF, RGB, redimensionnement) ;
  - API compatible Backend (`predict`, `check`, `get_games`) + classe `RealClassifier`.
"""

from __future__ import annotations

import io
import json
import logging
import os
import threading
import time
from pathlib import Path
from typing import Any

import torch
from PIL import Image, ImageOps, UnidentifiedImageError
from transformers import CLIPModel, CLIPProcessor

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("AI_MODEL_NAME", "openai/clip-vit-base-patch32")
CLASSES_FILE = Path(__file__).resolve().parent / "classes.json"
MAX_IMAGE_SIDE = 1024
DEFAULT_THRESHOLD = 0.40
GAME_ALIASES = {"flowers": "plants"}

_init_lock = threading.Lock()
_model: CLIPModel | None = None
_processor: CLIPProcessor | None = None
_device: str = "cpu"
_text_index: dict[str, tuple[list[str], torch.Tensor]] = {}


def _load_config() -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Charge la configuration des jeux, cibles et distracteurs depuis classes.json."""
    with CLASSES_FILE.open(encoding="utf-8") as f:
        raw = json.load(f)
    distracteurs = raw.pop("_distracteurs", [])
    return raw, distracteurs


_config, _distracteurs = _load_config()


def _resolve_game(game: str) -> str:
    """Resout les alias de jeu (ex. 'flowers' -> 'plants') et verifie son existence."""
    canonical = GAME_ALIASES.get(game, game)
    if canonical not in _config:
        raise ValueError(f"Jeu inconnu : {game}. Jeux possibles : {list(_config)}")
    return canonical


def _target_prompts(target_cfg: str | dict[str, Any]) -> list[str]:
    """Extrait la liste des prompts textuels d'une cible (retrocompatible str ou dict)."""
    if isinstance(target_cfg, str):
        return [target_cfg]
    if "prompts" in target_cfg and target_cfg["prompts"]:
        return list(target_cfg["prompts"])
    if "prompt" in target_cfg:
        return [target_cfg["prompt"]]
    raise ValueError(f"Configuration de cible invalide : {target_cfg}")


def _target_display_name(label: str, target_cfg: str | dict[str, Any]) -> str:
    """Retourne le nom affichable d'une cible."""
    if isinstance(target_cfg, dict) and "display_name" in target_cfg:
        return str(target_cfg["display_name"])
    return label.replace("_", " ").capitalize()


def _extract_tensor(output: Any) -> torch.Tensor:
    """Compatibilite transformers 4.x (Tensor) et 5.x (BaseModelOutputWithPooling)."""
    if isinstance(output, torch.Tensor):
        return output
    if hasattr(output, "pooler_output") and output.pooler_output is not None:
        return output.pooler_output
    if hasattr(output, "text_embeds") and output.text_embeds is not None:
        return output.text_embeds
    if hasattr(output, "image_embeds") and output.image_embeds is not None:
        return output.image_embeds
    raise TypeError(f"Format de sortie CLIP inattendu : {type(output)}")


def _encode_prompts(
    model: CLIPModel, processor: CLIPProcessor, prompts: list[str], device: str
) -> torch.Tensor:
    """Encode une liste de prompts en vecteurs L2-normalises."""
    inputs = processor(text=prompts, return_tensors="pt", padding=True, truncation=True)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        feats = _extract_tensor(model.get_text_features(**inputs))
        feats = feats / feats.norm(dim=-1, keepdim=True)
    return feats


def _build_text_index(
    model: CLIPModel, processor: CLIPProcessor, device: str
) -> dict[str, tuple[list[str], torch.Tensor]]:
    """
    Precalcule une seule fois les embeddings textuels par jeu et pour l'index global ('__all__').
    Chaque classe avec plusieurs prompts recoit la moyenne L2-normalisee de ses prompts.
    """
    index: dict[str, tuple[list[str], torch.Tensor]] = {}

    distractor_embeds = (
        _encode_prompts(model, processor, _distracteurs, device)
        if _distracteurs
        else None
    )

    all_labels: list[str] = []
    all_vectors: list[torch.Tensor] = []

    for game_id, game_cfg in _config.items():
        game_labels: list[str] = []
        game_vectors: list[torch.Tensor] = []

        for label, target_cfg in game_cfg["cibles"].items():
            prompts = _target_prompts(target_cfg)
            emb = _encode_prompts(model, processor, prompts, device).mean(dim=0)
            emb = emb / emb.norm(dim=-1, keepdim=True)

            game_labels.append(label)
            game_vectors.append(emb)
            all_labels.append(label)
            all_vectors.append(emb)

        if distractor_embeds is not None:
            for d_emb in distractor_embeds:
                game_labels.append("autre")
                game_vectors.append(d_emb)

        index[game_id] = (game_labels, torch.stack(game_vectors, dim=0))

    if distractor_embeds is not None:
        for d_emb in distractor_embeds:
            all_labels.append("autre")
            all_vectors.append(d_emb)

    index["__all__"] = (all_labels, torch.stack(all_vectors, dim=0))
    return index


def _load_from_pretrained_offline_first(
    loader: Any, model_name: str
) -> Any:
    """Charge depuis le cache local en priorite pour eviter les delais reseau."""
    try:
        return loader.from_pretrained(model_name, local_files_only=True)
    except OSError:
        logger.info("Cache local absent pour %s, telechargement depuis Hugging Face...", model_name)
        return loader.from_pretrained(model_name)


def _ensure_loaded() -> tuple[CLIPModel, CLIPProcessor, str, dict[str, tuple[list[str], torch.Tensor]]]:
    """Initialise le modele CLIP et l'index textuel une seule fois (thread-safe)."""
    global _model, _processor, _device, _text_index

    if _model is not None and _processor is not None:
        return _model, _processor, _device, _text_index

    with _init_lock:
        if _model is not None and _processor is not None:
            return _model, _processor, _device, _text_index

        requested_device = os.getenv("AI_DEVICE")
        device = requested_device or ("cuda" if torch.cuda.is_available() else "cpu")

        logger.info("[IA] Chargement du modele %s sur %s ...", MODEL_NAME, device)
        model = _load_from_pretrained_offline_first(CLIPModel, MODEL_NAME).to(device).eval()
        processor = _load_from_pretrained_offline_first(CLIPProcessor, MODEL_NAME)
        text_index = _build_text_index(model, processor, device)

        _device = device
        _model = model
        _processor = processor
        _text_index = text_index
        logger.info("[IA] Modele pret sur %s. Jeux : %s", device, list(_config.keys()))

    return _model, _processor, _device, _text_index


def warmup() -> None:
    """Precharge explicitement le modele et les embeddings (recommande au demarrage serveur)."""
    _ensure_loaded()


def preprocess(image_bytes: bytes) -> Image.Image:
    """Valide, corrige l'orientation EXIF, convertit en RGB et redimensionne l'image."""
    if not image_bytes:
        raise ValueError("Image vide : aucun octet recu.")

    try:
        image = Image.open(io.BytesIO(image_bytes))
        image = ImageOps.exif_transpose(image)
        image = image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(f"Image invalide ou corrompue : {exc}") from exc

    if max(image.size) > MAX_IMAGE_SIDE:
        image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)
    return image


def get_games() -> dict[str, dict[str, Any]]:
    """Retourne le catalogue des jeux et de leurs cibles."""
    return {
        game_id: {
            "titre": cfg["titre"],
            "description": cfg.get("description", ""),
            "points": cfg["points"],
            "max_attempts": cfg.get("max_attempts", 3),
            "min_confidence": cfg.get("min_confidence", DEFAULT_THRESHOLD),
            "cibles": list(cfg["cibles"].keys()),
            "cibles_details": [
                {
                    "model_class": label,
                    "display_name": _target_display_name(label, target_cfg),
                }
                for label, target_cfg in cfg["cibles"].items()
            ],
        }
        for game_id, cfg in _config.items()
    }


def get_all_classes() -> dict[str, list[str]]:
    """Retourne la liste exacte des classes par jeu (pour synchronisation Backend)."""
    return {game_id: list(cfg["cibles"].keys()) for game_id, cfg in _config.items()}


def predict(
    image_bytes: bytes,
    game: str | None = None,
    top_k: int = 3,
    include_other: bool = True,
) -> list[dict[str, Any]]:
    """
    Classifie une image en zero-shot et retourne les `top_k` classes les plus probables.

    Args:
        image_bytes: octets bruts de l'image (JPEG, PNG, WebP).
        game: identifiant du jeu ('plants', 'objects', 'traffic_signs', ou alias 'flowers').
              Si None, classe parmi toutes les cibles de tous les jeux.
        top_k: nombre maximal de classes retournees.
        include_other: si False, exclut le bucket distracteur 'autre' du classement final.
    """
    if top_k < 1:
        raise ValueError("top_k doit etre superieur ou egal a 1.")

    index_key = _resolve_game(game) if game is not None else "__all__"
    image = preprocess(image_bytes)

    model, processor, device, text_index = _ensure_loaded()
    labels, text_embeds = text_index[index_key]

    inputs = processor(images=image, return_tensors="pt")
    pixel_values = inputs["pixel_values"].to(device)

    with torch.no_grad():
        image_embeds = _extract_tensor(model.get_image_features(pixel_values=pixel_values))
        image_embeds = image_embeds / image_embeds.norm(dim=-1, keepdim=True)
        logits = (image_embeds @ text_embeds.T) * model.logit_scale.exp()
        probs = logits.softmax(dim=-1)[0].cpu().tolist()

    scores: dict[str, float] = {}
    for label, prob in zip(labels, probs):
        if not include_other and label == "autre":
            continue
        scores[label] = scores.get(label, 0.0) + float(prob)

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return [{"label": label, "score": round(min(max(score, 0.0), 1.0), 4)} for label, score in ranked[:top_k]]


def check(
    image_bytes: bytes,
    game: str,
    target: str,
    threshold: float | None = None,
) -> dict[str, Any]:
    """
    Verifie si l'image correspond a la cible demandee pour un jeu donne.
    """
    canonical_game = _resolve_game(game)
    game_cfg = _config[canonical_game]
    if target not in game_cfg["cibles"]:
        raise ValueError(f"Cible '{target}' inconnue pour le jeu '{canonical_game}'")

    effective_threshold = (
        game_cfg.get("min_confidence", DEFAULT_THRESHOLD)
        if threshold is None
        else threshold
    )

    t0 = time.perf_counter()
    top = predict(image_bytes, game=canonical_game, top_k=5)
    best = top[0]
    target_score = next((item["score"] for item in top if item["label"] == target), 0.0)
    correct = best["label"] == target and best["score"] >= effective_threshold

    return {
        "correct": correct,
        "predicted": best["label"],
        "score": best["score"],
        "target_score": target_score,
        "threshold": effective_threshold,
        "top": top[:3],
        "time_ms": int((time.perf_counter() - t0) * 1000),
    }


if __name__ == "__main__":
    import sys

    logging.basicConfig(level=logging.INFO, format="%(message)s")

    if len(sys.argv) == 2 and sys.argv[1] == "--list":
        print(json.dumps(get_games(), indent=2, ensure_ascii=False))
        sys.exit(0)

    if len(sys.argv) != 4:
        print("Usage : python ai_model.py <image> <jeu> <cible>")
        print("        python ai_model.py --list")
        print(json.dumps(get_all_classes(), indent=2, ensure_ascii=False))
        sys.exit(0)

    with open(sys.argv[1], "rb") as f:
        result = check(f.read(), sys.argv[2], sys.argv[3])
    print(json.dumps(result, indent=2, ensure_ascii=False))
