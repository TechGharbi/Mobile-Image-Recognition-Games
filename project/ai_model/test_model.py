"""
Tests unitaires et benchmark du module IA (`ai_model.py` et `real_classifier.py`).

Execution :
    python test_model.py
"""

from __future__ import annotations

import io
import time
from pathlib import Path

from PIL import Image

from ai_model import check, get_all_classes, get_games, predict
from real_classifier import RealClassifier

DOSSIER = Path(__file__).resolve().parent / "test_images"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def run_unit_tests() -> None:
    print("===== Tests unitaires du module IA =====")

    games = get_games()
    assert {"plants", "objects", "traffic_signs"} <= set(games.keys()), games.keys()
    all_classes = get_all_classes()
    assert "chaise" in all_classes["objects"]
    assert "rose" in all_classes["plants"]
    assert "stop" in all_classes["traffic_signs"]
    print("[OK] Catalogue des jeux et classes valide")

    # Image invalide / vide
    for bad_bytes in (b"", b"not-an-image"):
        try:
            predict(bad_bytes, game="objects")
            raise AssertionError("Une erreur ValueError etait attendue.")
        except ValueError:
            pass
    print("[OK] Validation des images vides ou corrompues")

    # Jeu / cible inconnue
    buf = io.BytesIO()
    Image.new("RGB", (128, 128), color=(180, 180, 180)).save(buf, format="JPEG")
    dummy_jpg = buf.getvalue()

    try:
        predict(dummy_jpg, game="jeu_inexistant")
        raise AssertionError("Une erreur ValueError etait attendue pour jeu inconnu.")
    except ValueError:
        pass

    # Retrocompatibilite alias 'flowers' -> 'plants'
    res_alias = predict(dummy_jpg, game="flowers", top_k=3)
    assert len(res_alias) == 3
    assert abs(sum(r["score"] for r in predict(dummy_jpg, game="plants", top_k=20)) - 1.0) < 0.02
    print("[OK] Alias 'flowers' et normalisation des probabilites")

    # Test de l'adaptateur Backend RealClassifier (sans game_id et avec game_id)
    clf = RealClassifier()
    assert clf.is_mock is False
    res_global = clf.classify(dummy_jpg)
    assert 0.0 <= res_global.confidence <= 1.0
    assert res_global.model_name
    print(f"[OK] RealClassifier.classify() global -> {res_global.predicted_class} ({res_global.confidence:.2f})")

    # Test sur image.png si present dans le dossier
    sample = Path(__file__).resolve().parent / "image.png"
    if sample.exists():
        img_bytes = sample.read_bytes()
        chk = check(img_bytes, game="objects", target="chaise")
        res_clf = clf.classify(img_bytes, game_id="objects")
        print(
            f"[OK] image.png -> check(objects/chaise): correct={chk['correct']} "
            f"score={chk['score']:.4f} time={chk['time_ms']}ms | "
            f"RealClassifier={res_clf.predicted_class}"
        )
        assert chk["correct"] is True
        assert res_clf.predicted_class == "chaise"


def run_dataset_benchmark() -> None:
    if not DOSSIER.exists():
        print("\n[INFO] Dossier test_images/ absent : benchmark ignore.")
        return

    game_dirs = sorted(p for p in DOSSIER.iterdir() if p.is_dir())
    if not game_dirs:
        print("\n[INFO] Aucune image dans test_images/ : benchmark ignore.")
        return

    for dossier_jeu in game_dirs:
        jeu = dossier_jeu.name
        total = top1 = top3 = 0
        temps: list[float] = []
        print(f"\n===== Benchmark Jeu : {jeu} =====")

        for dossier_cible in sorted(p for p in dossier_jeu.iterdir() if p.is_dir()):
            cible = dossier_cible.name
            ok_classe = n_classe = 0
            for img in sorted(dossier_cible.iterdir()):
                if img.suffix.lower() not in EXTENSIONS:
                    continue
                t0 = time.perf_counter()
                res = predict(img.read_bytes(), jeu, top_k=3)
                temps.append(time.perf_counter() - t0)
                labels = [r["label"] for r in res]
                total += 1
                n_classe += 1
                if labels[0] == cible:
                    top1 += 1
                    ok_classe += 1
                if cible in labels:
                    top3 += 1
                statut = "OK " if labels[0] == cible else "ERR"
                print(
                    f"  [{statut}] {cible:<22} {img.name:<25} -> "
                    f"{res[0]['label']} ({res[0]['score']:.2f})"
                )
            if n_classe:
                print(f"  >> {cible} : {ok_classe}/{n_classe} correct")

        if total:
            print(f"\nRESULTAT {jeu} : {total} images")
            print(f"  Precision top-1 : {100 * top1 / total:.1f} %")
            print(f"  Precision top-3 : {100 * top3 / total:.1f} %")
            print(f"  Temps moyen     : {1000 * sum(temps) / len(temps):.0f} ms / image")


if __name__ == "__main__":
    run_unit_tests()
    run_dataset_benchmark()
