import 'dart:async';

import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

import '../core/firestore_keys.dart';
import '../models/game_result.dart';
import '../models/player.dart';

/// Gestion des scores, de l'historique et du classement (Firestore).
///
/// Structure :
///   users/{uid}                 -> profil privé (nom, email, totalPoints, fcmToken…)
///   users/{uid}/games/{gameId}  -> historique des parties
///   leaderboard/{uid}           -> entrée publique du classement (nom + points)
class ScoreService {
  ScoreService._();
  static final ScoreService instance = ScoreService._();

  final FirebaseFirestore _db = FirebaseFirestore.instance;
  final FirebaseAuth _auth = FirebaseAuth.instance;

  String get uid {
    final user = _auth.currentUser;
    if (user == null) throw StateError('Aucun utilisateur connecté');
    return user.uid;
  }

  DocumentReference<Map<String, dynamic>> get _userRef =>
      _db.collection(FsKeys.users).doc(uid);

  CollectionReference<Map<String, dynamic>> get _leaderboardCol =>
      _db.collection(FsKeys.leaderboard);

  // ---------------------------------------------------------------------------
  // PROFIL
  // ---------------------------------------------------------------------------

  /// Crée le profil + l'entrée de classement s'ils n'existent pas encore.
  /// (Utile si le module d'authentification ne l'a pas déjà fait.)
  Future<void> ensureUserDocument({String? firstName, String? lastName}) async {
    final user = _auth.currentUser!;
    final ref = _db.collection(FsKeys.users).doc(user.uid);
    final snap = await ref.get();
    if (snap.exists) return;

    final name = '${firstName ?? ''} ${lastName ?? ''}'.trim();
    final batch = _db.batch();
    batch.set(ref, {
      'firstName': firstName ?? '',
      'lastName': lastName ?? '',
      'email': user.email ?? '',
      FsKeys.totalPoints: 0,
      FsKeys.gamesPlayed: 0,
      'createdAt': FieldValue.serverTimestamp(),
    });
    batch.set(_leaderboardCol.doc(user.uid), {
      'displayName': name.isEmpty ? 'Joueur' : name,
      FsKeys.totalPoints: 0,
      FsKeys.gamesPlayed: 0,
      'updatedAt': FieldValue.serverTimestamp(),
    });
    await batch.commit();
  }

  /// Profil du joueur connecté en temps réel (nom, points…).
  Stream<Player?> watchMyProfile() {
    return _userRef.snapshots().map(
          (s) => s.exists ? Player.fromMap(s.id, s.data()!) : null,
        );
  }

  // ---------------------------------------------------------------------------
  // SAUVEGARDE D'UNE PARTIE
  // ---------------------------------------------------------------------------

  /// Enregistre une partie : historique + points cumulés + classement,
  /// le tout dans UN SEUL batch atomique (tout passe ou rien ne passe).
  ///
  /// À appeler une fois que le backend a validé la réponse.
  Future<void> saveGameResult({
    required String gameId,
    required String gameName,
    required int attempts,
    required int score,
    bool success = true,
  }) async {
    final userRef = _userRef;
    final profile = await userRef.get();
    final name = Player.fromMap(userRef.id, profile.data() ?? {}).displayName;

    final gameRef = userRef.collection(FsKeys.games).doc();
    final lbRef = _leaderboardCol.doc(userRef.id);

    final batch = _db.batch();

    // 1) Historique
    batch.set(gameRef, {
      'gameId': gameId,
      'gameName': gameName,
      'date': FieldValue.serverTimestamp(),
      'attempts': attempts,
      'score': score,
      'success': success,
    });

    // 2) Profil privé : cumul des points (increment = sûr même en concurrence)
    batch.set(
      userRef,
      {
        FsKeys.totalPoints: FieldValue.increment(score),
        FsKeys.gamesPlayed: FieldValue.increment(1),
        'lastPlayedAt': FieldValue.serverTimestamp(),
      },
      SetOptions(merge: true),
    );

    // 3) Classement public
    batch.set(
      lbRef,
      {
        'displayName': name,
        FsKeys.totalPoints: FieldValue.increment(score),
        FsKeys.gamesPlayed: FieldValue.increment(1),
        'updatedAt': FieldValue.serverTimestamp(),
      },
      SetOptions(merge: true),
    );

    // Hors-ligne, commit() n'est résolu qu'au retour du réseau. Firestore garde
    // l'écriture en file d'attente et la synchronise plus tard : on ne bloque
    // donc pas le jeu plus de 10 s.
    await batch.commit().timeout(const Duration(seconds: 10), onTimeout: () {});
  }

  // ---------------------------------------------------------------------------
  // HISTORIQUE
  // ---------------------------------------------------------------------------

  Stream<List<GameResult>> watchHistory({int limit = 100}) {
    return _userRef
        .collection(FsKeys.games)
        .orderBy('date', descending: true)
        .limit(limit)
        .snapshots()
        .map((s) => s.docs.map(GameResult.fromDoc).toList());
  }

  // ---------------------------------------------------------------------------
  // CLASSEMENT
  // ---------------------------------------------------------------------------

  /// Top N joueurs, mis à jour automatiquement après chaque partie.
  Stream<List<Player>> watchLeaderboard({int limit = 50}) {
    return _leaderboardCol
        .orderBy(FsKeys.totalPoints, descending: true)
        .limit(limit)
        .snapshots()
        .map((s) => s.docs.map((d) => Player.fromMap(d.id, d.data())).toList());
  }

  /// Rang = 1 + nombre de joueurs ayant strictement plus de points.
  /// Retourne 0 si le rang est inconnu (ex: hors-ligne).
  Future<int> getRank(int points) async {
    try {
      final agg = await _leaderboardCol
          .where(FsKeys.totalPoints, isGreaterThan: points)
          .count()
          .get();
      return (agg.count ?? 0) + 1;
    } catch (_) {
      return 0;
    }
  }

  /// Rang du joueur connecté, recalculé à chaque changement de ses points.
  Stream<int> watchMyRank() {
    return _leaderboardCol.doc(uid).snapshots().asyncMap((s) {
      final pts = (s.data()?[FsKeys.totalPoints] as num?)?.toInt() ?? 0;
      return getRank(pts);
    });
  }
}
