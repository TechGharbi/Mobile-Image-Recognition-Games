"""Compare les seuils 0.4 et 0.5 sur les photos de test.

A placer dans project/ai_model/.
  python calibrer_seuil.py --init   crée les dossiers test_images/<jeu>/<classe>/
  python calibrer_seuil.py          mesure les résultats pour chaque seuil
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DOSSIER = ICI / "test_images"
SEUILS = (0.4, 0.5)
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def initialiser():
    config = json.loads((ICI / "classes.json").read_text(encoding="utf-8"))
    for jeu, cfg in config.items():
        if jeu.startswith("_"):
            continue
        for classe in [*cfg["cibles"], "autre"]:
            (DOSSIER / jeu / classe).mkdir(parents=True, exist_ok=True)
    print(f"Dossiers créés dans {DOSSIER}")


def mesurer():
    from ai_model import predict

    jeux = sorted(p for p in DOSSIER.glob("*") if p.is_dir())
    total = 0
    for jeu in jeux:
        resultats = []
        for img in sorted(jeu.glob("*/*")):
            if img.suffix.lower() in EXTENSIONS:
                meilleur = predict(img.read_bytes(), game=jeu.name, top_k=1)[0]
                resultats.append((img.parent.name, meilleur["label"], meilleur["score"]))
        if not resultats:
            continue
        total += len(resultats)
        bonnes = [r for r in resultats if r[0] != "autre"]
        print(f"\n== {jeu.name} : {len(resultats)} photos")
        for s in SEUILS:
            acceptees = sum(v == p and c >= s for v, p, c in bonnes)
            # Fausse acceptation : une autre cible que la vraie passerait.
            fausses = sum(p not in (v, "autre") and c >= s for v, p, c in resultats)
            taux = f"{100 * acceptees / len(bonnes):.0f} %" if bonnes else "-"
            print(f"  seuil {s} : bonnes photos acceptées {acceptees}/{len(bonnes)} ({taux}), "
                  f"fausses acceptations {fausses}/{len(resultats)}")
    if not total:
        print("Aucune photo trouvée. Lancez --init puis ajoutez des photos.")


if __name__ == "__main__":
    initialiser() if "--init" in sys.argv else mesurer()
