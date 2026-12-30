/// Représente un joueur (document `users/{uid}` ou `leaderboard/{uid}`).
class Player {
  final String uid;
  final String displayName;
  final int totalPoints;
  final int gamesPlayed;

  const Player({
    required this.uid,
    required this.displayName,
    required this.totalPoints,
    required this.gamesPlayed,
  });

  factory Player.fromMap(String id, Map<String, dynamic> d) {
    String name = (d['displayName'] as String?)?.trim() ?? '';
    if (name.isEmpty) {
      final first = (d['firstName'] ?? d['prenom'] ?? '').toString();
      final last = (d['lastName'] ?? d['nom'] ?? '').toString();
      name = '$first $last'.trim();
    }
    if (name.isEmpty) name = 'Joueur';

    return Player(
      uid: id,
      displayName: name,
      totalPoints: (d['totalPoints'] as num?)?.toInt() ?? 0,
      gamesPlayed: (d['gamesPlayed'] as num?)?.toInt() ?? 0,
    );
  }
}
