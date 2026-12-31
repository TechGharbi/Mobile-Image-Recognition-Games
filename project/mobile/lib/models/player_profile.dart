import 'package:cloud_firestore/cloud_firestore.dart';
import '../core/firestore_paths.dart';

/// Profil du joueur connecté (document users/{uid}).
class PlayerProfile {
  final String uid;
  final String displayName;
  final int totalPoints;

  const PlayerProfile({
    required this.uid,
    required this.displayName,
    required this.totalPoints,
  });

  factory PlayerProfile.fromDoc(DocumentSnapshot<Map<String, dynamic>> doc) {
    final d = doc.data() ?? <String, dynamic>{};

    var name = (d[FS.displayName] as String? ?? '').trim();
    if (name.isEmpty) {
      final first = (d[FS.firstName] as String? ?? '').trim();
      final last = (d[FS.lastName] as String? ?? '').trim();
      name = '$first $last'.trim();
    }

    return PlayerProfile(
      uid: doc.id,
      displayName: name.isEmpty ? 'Joueur' : name,
      totalPoints: (d[FS.totalPoints] as num?)?.toInt() ?? 0,
    );
  }
}
