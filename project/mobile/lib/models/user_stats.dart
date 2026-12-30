import 'game_result.dart';

/// Statistiques personnelles d'un joueur.
///
/// total_points vient de users/{uid} ; le nombre de parties et le taux de
/// réussite sont calculés à partir de l'historique (users/{uid}/games).
class UserStats {
  final int totalPoints;
  final int gamesPlayed;
  final int gamesWon;

  const UserStats({
    required this.totalPoints,
    required this.gamesPlayed,
    required this.gamesWon,
  });

  static const empty = UserStats(totalPoints: 0, gamesPlayed: 0, gamesWon: 0);

  factory UserStats.fromGames(int totalPoints, List<GameResult> games) {
    return UserStats(
      totalPoints: totalPoints,
      gamesPlayed: games.length,
      gamesWon: games.where((g) => g.isSuccess).length,
    );
  }

  /// Taux de réussite en pourcentage (0-100).
  int get successRate =>
      gamesPlayed == 0 ? 0 : ((gamesWon / gamesPlayed) * 100).round();
}
