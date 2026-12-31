/// Noms des collections et des champs Firestore.
///
/// Ils correspondent EXACTEMENT à ceux du Backend M4 (FastAPI) :
///
///   users/{uid}                -> total_points, displayName, fcmToken
///   users/{uid}/games/{id}     -> points, game_name, game_id, target_id,
///                                 attempts, is_success, played_at
///
/// => UN SEUL endroit à modifier si un nom change.
class FS {
  FS._();

  // Collections
  static const users = 'users';
  static const games = 'games'; // sous-collection : users/{uid}/games

  // Champs de users/{uid}
  static const totalPoints = 'total_points';
  static const displayName = 'displayName';
  static const fcmToken = 'fcmToken';
  // Champs de profil écrits à l'inscription (repli si displayName est absent)
  static const firstName = 'firstName';
  static const lastName = 'lastName';
  static const email = 'email';

  // Champs de users/{uid}/games/{id}
  static const points = 'points';
  static const gameName = 'game_name';
  static const gameId = 'game_id';
  static const targetId = 'target_id';
  static const attempts = 'attempts';
  static const isSuccess = 'is_success';
  static const playedAt = 'played_at';

  // Topic FCM des notifications générales (nouveau leader)
  static const allPlayersTopic = 'all_players';
}
