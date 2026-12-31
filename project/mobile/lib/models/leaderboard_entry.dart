import 'package:cloud_firestore/cloud_firestore.dart';
import '../core/firestore_paths.dart';

/// Une ligne du classement général (un document de la collection users).
class LeaderboardEntry {
  final String uid;
  final String name;
  final int points;

  const LeaderboardEntry({
    required this.uid,
    required this.name,
    required this.points,
  });

  factory LeaderboardEntry.fromDoc(DocumentSnapshot<Map<String, dynamic>> doc) {
    final d = doc.data() ?? <String, dynamic>{};

    var name = (d[FS.displayName] as String? ?? '').trim();
    if (name.isEmpty) {
      final first = (d[FS.firstName] as String? ?? '').trim();
      final last = (d[FS.lastName] as String? ?? '').trim();
      name = '$first $last'.trim();
    }

    return LeaderboardEntry(
      uid: doc.id,
      name: name.isEmpty ? 'Joueur' : name,
      points: (d[FS.totalPoints] as num?)?.toInt() ?? 0,
    );
  }
}
