/// Noms des collections / champs Firestore (un seul endroit à modifier
/// si l'équipe d'authentification utilise d'autres noms).
class FsKeys {
  FsKeys._();

  // Collections
  static const users = 'users'; // profil privé  : users/{uid}
  static const games = 'games'; // historique    : users/{uid}/games/{id}
  static const leaderboard = 'leaderboard'; // classement public : leaderboard/{uid}

  // Champs communs
  static const totalPoints = 'totalPoints';
  static const gamesPlayed = 'gamesPlayed';
}
