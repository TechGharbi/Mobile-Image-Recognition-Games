import 'package:cloud_firestore/cloud_firestore.dart';

/// Une partie terminée (document `users/{uid}/games/{id}`).
class GameResult {
  final String id;
  final String gameId; // identifiant du jeu (ex: "plants", "objects", "signs")
  final String gameName; // nom affiché
  final DateTime date;
  final int attempts; // nombre de tentatives
  final int score; // score obtenu
  final bool success;

  const GameResult({
    required this.id,
    required this.gameId,
    required this.gameName,
    required this.date,
    required this.attempts,
    required this.score,
    required this.success,
  });

  factory GameResult.fromDoc(QueryDocumentSnapshot<Map<String, dynamic>> doc) {
    final d = doc.data();
    return GameResult(
      id: doc.id,
      gameId: (d['gameId'] ?? '') as String,
      gameName: (d['gameName'] ?? d['gameId'] ?? '') as String,
      // serverTimestamp est null tant que le serveur n'a pas confirmé
      date: (d['date'] as Timestamp?)?.toDate() ?? DateTime.now(),
      attempts: (d['attempts'] as num?)?.toInt() ?? 1,
      score: (d['score'] as num?)?.toInt() ?? 0,
      success: (d['success'] as bool?) ?? false,
    );
  }
}
