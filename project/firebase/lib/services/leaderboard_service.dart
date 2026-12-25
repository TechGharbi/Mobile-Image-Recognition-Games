import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

import '../core/firestore_paths.dart';
import '../models/leaderboard_entry.dart';

/// Classement général.
///
/// Le classement est calculé depuis la collection `users`, triée par
/// `total_points` décroissant. Avec `snapshots()`, il se met à jour
/// AUTOMATIQUEMENT dès que le Backend enregistre une partie.
///
/// Les joueurs sans `total_points` (aucune partie encore gagnée) n'apparaissent
/// pas dans le classement : Firestore ignore les documents sans le champ trié.
class LeaderboardService {
  LeaderboardService({FirebaseFirestore? firestore, FirebaseAuth? auth})
      : _db = firestore ?? FirebaseFirestore.instance,
        _auth = auth ?? FirebaseAuth.instance;

  final FirebaseFirestore _db;
  final FirebaseAuth _auth;

  /// Top N des joueurs, en temps réel.
  Stream<List<LeaderboardEntry>> watchTop({int limit = 50}) {
    return _db
        .collection(FS.users)
        .orderBy(FS.totalPoints, descending: true)
        .limit(limit)
        .snapshots()
        .map((snap) => snap.docs.map(LeaderboardEntry.fromDoc).toList());
  }

  /// Rang correspondant à un nombre de points
  /// = (nombre de joueurs strictement meilleurs) + 1.
  /// Les égalités partagent le même rang.
  Future<int> getRankForPoints(int points) async {
    final agg = await _db
        .collection(FS.users)
        .where(FS.totalPoints, isGreaterThan: points)
        .count()
        .get();
    return (agg.count ?? 0) + 1;
  }

  /// Rang de l'utilisateur connecté, recalculé à chaque changement de ses points.
  Stream<int> watchMyRank() {
    final uid = _auth.currentUser?.uid;
    if (uid == null) return const Stream<int>.empty();
    return _db.collection(FS.users).doc(uid).snapshots().asyncMap((snap) {
      final points = (snap.data()?[FS.totalPoints] as num?)?.toInt() ?? 0;
      return getRankForPoints(points);
    });
  }

  /// Rang ponctuel de l'utilisateur connecté.
  Future<int?> getMyRank() async {
    final uid = _auth.currentUser?.uid;
    if (uid == null) return null;
    final snap = await _db.collection(FS.users).doc(uid).get();
    final points = (snap.data()?[FS.totalPoints] as num?)?.toInt() ?? 0;
    return getRankForPoints(points);
  }
}
