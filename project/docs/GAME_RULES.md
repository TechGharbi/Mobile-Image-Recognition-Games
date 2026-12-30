# Règles des jeux (Membre 7)

## Règles communes
1. L'application propose une cible ; le joueur la photographie (3 tentatives au maximum).
2. Réponse correcte : classe prédite = cible et confiance >= 0.5.
3. Réussite : son de réussite et points. Échec : son d'erreur et nouvelle tentative.
4. Après la 3e tentative ratée : partie perdue, 0 point.
5. Le résultat est enregistré une seule fois par partie.

## Jeux
| Jeu | Classes | Points |
|---|---|---|
| plants | rose, tulipe, tournesol, marguerite, pissenlit, lavande, orchidee, lys, jasmin, bougainvillier | 10 |
| objects | chaise, table, bouteille, tasse, ordinateur, telephone, livre, sac_a_dos, horloge, clavier, stylo, lunettes | 10 |
| traffic_signs | stop, cedez_le_passage, sens_interdit, limitation_vitesse, passage_pieton, interdiction_stationner, rond_point, feu_tricolore | 15 |

Panneaux : ne jamais photographier en conduisant ni depuis la chaussée.

## Décisions proposées (à valider par l'équipe)
- Seuil 0.5 provisoire (`classes.json` indique encore 0.4) ; à confirmer avec `calibrer_seuil.py`.
- Classe `autre` : « Objet non reconnu », 0 point, tentative non décomptée (à faire dans Flutter ;
  le backend répond actuellement `wrong_class`).

## Tests
Automatiques : `project/backend/tests/test_regles_jeux.py`.
À faire : nouvelle tentative et coupure réseau (M2), historique et classement (M6), vraies photos (M5).

## Anomalies à corriger
- Envoyer deux fois le même résultat à `/results` ajoute deux fois les points.
- Le contrat API réserve l'écriture des scores au backend, mais la branche `khadidja` écrit depuis Flutter.
