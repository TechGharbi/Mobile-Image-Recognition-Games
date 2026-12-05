# Interface IA ↔ Backend

Ce document décrit ce que le **Membre 5 (IA)** doit fournir au **Membre 4 (Backend)**.

## Ce que M5 doit livrer

Une classe Python qui hérite de `ImageClassifier`
(fichier `backend/app/services/ai/base.py`) :

```python
from app.services.ai.base import ClassificationResult, ClassPrediction, ImageClassifier

class RealClassifier(ImageClassifier):
    model_name = "nom-du-modele"
    is_mock = False

    def __init__(self) -> None:
        # Charger le modèle UNE SEULE FOIS ici (pas à chaque requête).
        ...

    def classify(self, image_bytes: bytes) -> ClassificationResult:
        # 1. décoder image_bytes (JPEG/PNG/WebP) -> prétraitement
        # 2. inférence
        # 3. retourner le résultat
        return ClassificationResult(
            predicted_class="rose",          # nom EXACT de la classe
            confidence=0.93,                 # entre 0 et 1
            alternatives=[ClassPrediction(label="tulip", confidence=0.04)],
            model_name=self.model_name,
            is_mock=False,
        )
```

## Entrée
- `image_bytes` : contenu de l'image en mémoire, déjà validé (JPEG, PNG ou WebP, max 10 Mo).

## Sortie
| Champ | Type | Règle |
|---|---|---|
| `predicted_class` | str | Nom **exact** de la classe du modèle |
| `confidence` | float | Entre 0 et 1 |
| `alternatives` | liste | Optionnel, triée par confiance décroissante |
| `model_name` | str | Nom du modèle |
| `is_mock` | bool | `False` pour le vrai modèle |

## Ce que M5 doit nous communiquer (bloquant)
1. Le **modèle choisi** et les **dépendances** (compatibles Python 3.11), à ajouter à `requirements.txt`.
2. La **liste exacte des classes** (orthographe incluse) : elles remplaceront les `PLACEHOLDER_*` dans `games.json`.
3. Le **prétraitement** attendu (taille d'entrée, normalisation).
4. Les **fichiers de poids** : ne pas les commiter s'ils sont volumineux (convenir d'un partage hors Git).

## Branchement
Quand la classe est prête : `AI_PROVIDER=real` dans `.env` et branchement dans `backend/app/services/ai/factory.py`.