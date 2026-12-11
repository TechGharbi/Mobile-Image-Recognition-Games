# Contrat API Backend ↔ Flutter

**Version :** 0.1.0 (Phase 1) · **Responsable :** Membre 4 (Backend)
**Destinataires :** M1 (interfaces), M2 (caméra), M3 (authentification), M6 (scores), M7 (règles/tests)

> ⚠️ **Phase 1 : services simulés.** Tant que les réponses contiennent
> `"mock": true`, la classification IA et/ou la sauvegarde des scores sont
> **simulées**. Ne pas les présenter comme réelles.

---

## 1. URL de base

| Environnement | URL de base |
|---|---|
| Émulateur Android | `http://10.0.2.2:8000/api/v1` |
| Simulateur iOS / Flutter Web (même PC) | `http://127.0.0.1:8000/api/v1` |
| Téléphone réel (même Wi-Fi que le PC) | `http://<IP_DU_PC>:8000/api/v1` |

- `10.0.2.2` est l'adresse du PC vue depuis l'émulateur Android (`localhost` ne fonctionne pas).
- Téléphone réel : le Backend doit être lancé avec
  `uvicorn app.main:app --reload --host 0.0.0.0`, et Python doit être autorisé dans le pare-feu Windows.
- Documentation interactive (Swagger) : `http://127.0.0.1:8000/docs`
- Toutes les réponses sont en **JSON UTF-8**, sauf indication contraire.

## 2. Authentification

- **Phase 1 : aucune.** `user_id` est un simple texte envoyé par Flutter.
- **Plus tard (quand M3 est prêt)** : Flutter enverra l'en-tête
  `Authorization: Bearer <Firebase ID Token>` et le Backend vérifiera le token.
  Prévoir dès maintenant cet en-tête dans le client HTTP.
- `user_id` doit être l'**UID Firebase** de l'utilisateur connecté.

## 3. Flux d'une partie

```
1. GET  /games                -> afficher les jeux
2. GET  /games/{game_id}      -> afficher les cibles (target)
3. (l'app choisit une cible, ex. plants_01, attempt_number = 1)
4. POST /classify             -> envoyer la photo, reçoit predicted_class + confidence
5. POST /validate             -> envoyer predicted_class + confidence + target_id
        is_correct = true  -> son de réussite, afficher les points, aller à 6
        is_correct = false -> son d'erreur ; si attempts_remaining > 0,
                              nouvelle photo (attempt_number + 1, retour à 4)
6. POST /results              -> enregistrer la partie terminée (une seule fois)
```

- C'est **Flutter qui compte** `attempt_number` (1, 2, 3...).
- `/validate` **n'enregistre rien**. Seul `/results` enregistre la partie.
- Appeler `/results` **une fois par partie** : en cas de réussite, ou quand les tentatives sont épuisées.
- L'**historique** et le **classement** sont **lus directement dans Firestore** par Flutter
  (lecture seule). Le Backend est le seul à écrire. Structure à valider avec M6.

## 4. Format des erreurs (toutes les routes)

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Jeu 'inconnu' introuvable.",
    "details": null
  }
}
```

Flutter doit se baser sur **`error.code`** (stable) et non sur `message` (texte, peut changer).

| HTTP | `error.code` | Signification | Action Flutter |
|---|---|---|---|
| 400 | `INVALID_IMAGE` | Image absente, vide, corrompue | Demander de reprendre la photo |
| 400 | `BAD_REQUEST` | Requête incorrecte | Afficher une erreur générique |
| 401 | `UNAUTHORIZED` | Authentification requise/invalide (plus tard) | Reconnecter l'utilisateur |
| 404 | `NOT_FOUND` | Jeu ou cible inconnu | Recharger la liste des jeux |
| 405 | `METHOD_NOT_ALLOWED` | Mauvaise méthode HTTP | Bug côté app |
| 413 | `PAYLOAD_TOO_LARGE` | Image > 10 Mo | Compresser / redimensionner |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Format ≠ JPEG, PNG, WebP | Envoyer du JPEG |
| 422 | `VALIDATION_ERROR` | Champ manquant ou invalide | Bug côté app (voir `details`) |
| 500 | `INTERNAL_ERROR` | Erreur interne du serveur | Proposer de réessayer |
| 503 | `SERVICE_UNAVAILABLE` | Modèle IA ou stockage indisponible | Proposer de réessayer plus tard |

Pour `422`, `details` est une liste :
```json
{"error": {"code": "VALIDATION_ERROR", "message": "Données de requête invalides.",
           "details": [{"field": "confidence", "message": "Input should be less than or equal to 1"}]}}
```

Réseau coupé, délai dépassé : pas de réponse du serveur, à gérer côté Flutter (`SocketException`, `TimeoutException`).
**Délai conseillé pour `/classify` : 30 secondes.**

---

## 5. Endpoints

### 5.1 `GET /health`
Vérifier que le serveur répond (aussi disponible sur `/health` sans préfixe).

**Réponse 200**
```json
{
  "status": "ok",
  "app_name": "Mobile Image Recognition Games API",
  "version": "0.1.0",
  "environment": "development",
  "ai_provider": "mock",
  "storage_provider": "mock"
}
```
`ai_provider = "mock"` : classification simulée. `storage_provider = "mock"` : scores en mémoire.

---

### 5.2 `GET /games`
Liste des jeux actifs.

**Réponse 200**
```json
{
  "games": [
    {
      "id": "plants",
      "name": "Chasse aux plantes",
      "description": "Retrouvez la plante ou la fleur demandée et photographiez-la.",
      "category": "plants",
      "points_per_correct": 10,
      "max_attempts": 3,
      "targets_count": 2
    }
  ],
  "count": 1
}
```

---

### 5.3 `GET /games/{game_id}`
Détails d'un jeu, avec ses cibles.

**Paramètre de chemin :** `game_id` (ex. `plants`)

**Réponse 200**
```json
{
  "game": {
    "id": "plants",
    "name": "Chasse aux plantes",
    "description": "...",
    "category": "plants",
    "points_per_correct": 10,
    "max_attempts": 3,
    "min_confidence": 0.5,
    "is_active": true,
    "targets": [
      {
        "id": "plants_01",
        "display_name": "PLACEHOLDER Plante 1",
        "model_class": "PLACEHOLDER_plant_1",
        "image_url": null,
        "is_placeholder": true
      }
    ]
  }
}
```
- Afficher `display_name` à l'utilisateur. Ne jamais afficher `model_class`.
- `image_url` est `null` pour l'instant (image de référence à définir).
- `is_placeholder: true` : cible provisoire (la liste réelle dépend du modèle de M5).

**Erreurs :** `404 NOT_FOUND`

---

### 5.4 `POST /classify`
Envoyer une photo pour classification.

**Content-Type :** `multipart/form-data`

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `image` | fichier | oui | JPEG, PNG ou WebP, **10 Mo max** |
| `game_id` | texte | oui | ex. `plants` |
| `user_id` | texte | oui | UID Firebase |

**Réponse 200**
```json
{
  "status": "classified",
  "game_id": "plants",
  "user_id": "user_test",
  "image": {"content_type": "image/png", "width": 371, "height": 287, "size_bytes": 218682},
  "classification": {
    "predicted_class": "PLACEHOLDER_plant_1",
    "confidence": 0.62,
    "alternatives": [
      {"label": "PLACEHOLDER_plant_2", "confidence": 0.23}
    ],
    "model_name": "mock-classifier"
  },
  "mock": true
}
```
- `confidence` est entre 0 et 1.
- `alternatives` peut être vide.
- `mock: true` : **résultat simulé**, sans aucune vraie reconnaissance.
- Conserver `predicted_class` et `confidence` pour l'appel à `/validate`.
- `content_type` est le format **réel** détecté, pas celui déclaré par le client.

**Erreurs :** `400 INVALID_IMAGE`, `404 NOT_FOUND`, `413 PAYLOAD_TOO_LARGE`,
`415 UNSUPPORTED_MEDIA_TYPE`, `422 VALIDATION_ERROR`, `503 SERVICE_UNAVAILABLE`

**Recommandation M2 :** redimensionner (≈ 1024 px de côté max) et compresser en JPEG avant l'envoi.

**Exemple Dart** (package `http`) :
```dart
final request = http.MultipartRequest('POST', Uri.parse('$baseUrl/classify'))
  ..fields['game_id'] = gameId
  ..fields['user_id'] = userId
  ..files.add(await http.MultipartFile.fromPath(
    'image', imagePath,
    contentType: MediaType('image', 'jpeg'),
  ));
final streamed = await request.send().timeout(const Duration(seconds: 30));
final response = await http.Response.fromStream(streamed);
final data = jsonDecode(utf8.decode(response.bodyBytes));
if (response.statusCode != 200) {
  final code = data['error']['code'];
  // gérer selon la table des erreurs
}
```
(`MediaType` vient du package `http_parser`.)

---

### 5.5 `POST /validate`
Valider la réponse par rapport à la cible. **Ne relance pas l'IA et n'enregistre rien.**

**Content-Type :** `application/json`

```json
{
  "game_id": "plants",
  "user_id": "user_test",
  "target_id": "plants_01",
  "predicted_class": "PLACEHOLDER_plant_1",
  "confidence": 0.9,
  "attempt_number": 1
}
```

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `game_id` | string | oui | |
| `user_id` | string | oui | |
| `target_id` | string | oui | cible demandée à l'utilisateur |
| `predicted_class` | string | oui | valeur reçue de `/classify` |
| `confidence` | number 0..1 | oui | valeur reçue de `/classify` |
| `attempt_number` | integer ≥ 1 | non (défaut 1) | numéro de la tentative en cours |

**Réponse 200**
```json
{
  "is_correct": true,
  "reason": "correct",
  "points_awarded": 10,
  "expected_display_name": "PLACEHOLDER Plante 1",
  "attempts_remaining": 2,
  "mock": true
}
```

| `reason` | Signification |
|---|---|
| `correct` | Bonne classe et confiance suffisante |
| `wrong_class` | Mauvaise classe |
| `low_confidence` | Bonne classe, mais confiance sous le seuil du jeu |
| `max_attempts_reached` | `attempt_number` dépasse le maximum du jeu |

- `mock: true` : la **cible** est un PLACEHOLDER, donc le résultat n'est pas fiable.
- `points_awarded` n'est qu'**indicatif** : les points définitifs sont ceux de `/results`.

**Erreurs :** `404 NOT_FOUND` (jeu ou cible), `422 VALIDATION_ERROR`

---

### 5.6 `POST /results`
Enregistrer le résultat d'une partie terminée.

**Content-Type :** `application/json`

```json
{
  "game_id": "plants",
  "user_id": "user_test",
  "target_id": "plants_01",
  "attempts": 2,
  "is_success": true
}
```

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `game_id` | string | oui | |
| `user_id` | string | oui | |
| `target_id` | string | oui | |
| `attempts` | integer ≥ 1 | oui | tentatives utilisées (plafonné au maximum du jeu) |
| `is_success` | boolean | oui | la cible a-t-elle été trouvée ? |

⚠️ **Ne pas envoyer de `score`** : les points sont **recalculés par le serveur**.

**Réponse 200**
```json
{
  "result_id": "5b001ecac626499cb1f42a97c0a2d4ee",
  "game_id": "plants",
  "user_id": "user_test",
  "attempts": 1,
  "is_success": true,
  "points_awarded": 10,
  "total_points": 10,
  "played_at": "2026-12-05T01:03:17.850192Z",
  "mock": true
}
```
- `total_points` : nouveau total de l'utilisateur.
- `played_at` est en UTC (ISO 8601).
- `mock: true` : sauvegarde **simulée en mémoire**, rien n'est dans Firebase, et tout est perdu au redémarrage du serveur.

**Erreurs :** `404 NOT_FOUND`, `422 VALIDATION_ERROR`, `503 SERVICE_UNAVAILABLE`

---

## 6. Limites connues (Phase 1)

1. `/validate` et `/results` **font confiance** au client (`predicted_class`, `is_success`) : un client modifié pourrait tricher.
   Amélioration prévue : le serveur mémorise lui-même le résultat de `/classify` (ou le signe).
2. `user_id` n'est pas vérifié (pas de token pour l'instant).
3. Classes et cibles `PLACEHOLDER` : elles seront remplacées quand M5 aura choisi son modèle.
4. Pas encore de route pour l'historique ni le classement : lecture directe dans Firestore (à valider avec M6).

## 7. Historique du document

| Version | Date | Changement |
|---|---|---|
| 0.1.0 | 2026-12-05 | Version initiale (Phase 1, services simulés) |