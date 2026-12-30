import 'package:cloud_firestore/cloud_firestore.dart';
import '../core/firestore_paths.dart';

/// Une partie terminée : un document de users/{uid}/games/{record_id}.
/// Écrit par le Backend M4 ; Flutter ne fait que le lire.
class GameResult {
  final String id;
  final String gameId;
  final String gameName;
  final String targetId;
  final DateTime? playedAt;
  final int attempts;
  final int points;
  final bool isSuccess;

  const GameResult({
    required this.id,
    required this.gameId,
    required this.gameName,
    required this.targetId,
    required this.playedAt,
    required this.attempts,
    required this.points,
    required this.isSuccess,
  });

  factory GameResult.fromDoc(DocumentSnapshot<Map<String, dynamic>> doc) {
    final d = doc.data() ?? <String, dynamic>{};
    final points = (d[FS.points] as num?)?.toInt() ?? 0;
    return GameResult(
      id: doc.id,
      gameId: d[FS.gameId]?.toString() ?? '',
      gameName: (d[FS.gameName] as String?)?.trim().isNotEmpty == true
          ? d[FS.gameName] as String
          : 'Jeu',
      targetId: d[FS.targetId]?.toString() ?? '',
      playedAt: _toDate(d[FS.playedAt]),
      attempts: (d[FS.attempts] as num?)?.toInt() ?? 0,
      points: points,
      // Si is_success est absent, on déduit la réussite des points gagnés.
      isSuccess: d[FS.isSuccess] as bool? ?? points > 0,
    );
  }

  /// Accepte un Timestamp Firestore ou une date ISO 8601 en texte.
  static DateTime? _toDate(dynamic value) {
    if (value is Timestamp) return value.toDate();
    if (value is String) return DateTime.tryParse(value);
    return null;
  }
}
