// Données temporaires. Les clés suivent la structure Firestore du Membre 6.
const userName = 'Amina Benali';
const userPoints = 120;
const userRank = 4;
const games = [
  'Trouver une plante',
  'Trouver un objet',
  'Trouver un panneau',
];

const targets = [
  'Une plante',
  'Un objet',
  'Un panneau de signalisation',
];
const history = [
  {'game_name': 'Trouver une plante', 'played_at': '24/12/2026', 'attempts': 2, 'points': 10},
  {'game_name': 'Trouver un objet', 'played_at': '23/12/2026', 'attempts': 1, 'points': 10},
];
const leaders = [
  {'displayName': 'Yacine K.', 'total_points': 210},
  {'displayName': 'Sara M.', 'total_points': 180},
  {'displayName': 'Karim B.', 'total_points': 150},
  {'displayName': userName, 'total_points': userPoints},
];
