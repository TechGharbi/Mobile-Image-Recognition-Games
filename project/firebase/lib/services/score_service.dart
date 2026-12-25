import 'dart:async';

import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

import '../core/firestore_paths.dart';
import '../models/game_result.dart';
import '../models/player_profile.dart';
import '../models/user_stats.dart';
import 'leaderboard_service.dart';

/// Lecture des scores et de l'historique du joueur connecté.
///
/// IMPORTANT : Flutter n'ÉCRIT JAMAIS les scores. C'est le Backend M4
/// (Firebase Admin SDK) qui valide la réponse, calcule les points et écrit :
///   - users/{uid}.total_points
///   - users/{uid}/games/{record_id}
/// Les règles Firestore refusent toute écriture de ce type depuis l'app.
class ScoreService {
  ScoreService({FirebaseFirestore? firestore, FirebaseAuth? auth})
      : _db = firestore ?? FirebaseFirestore.instance,
        _auth = auth ?? FirebaseAuth.instance;

  /// Instance partagée (utilisée par les écrans existants : ScoreService.instance).
  static final ScoreService instance = ScoreService();

  final FirebaseFirestore _db;
  final FirebaseAuth _auth;

  DocumentReference<Map<String, dynamic>>? get _userRef {
    final uid = _auth.currentUser?.uid;
    return uid == null ? null : _db.collection(FS.users).doc(uid);
  }

  /// Historique des parties, de la plus récente à la plus ancienne.
  Stream<List<GameResult>> watchHistory({int limit = 100}) {
    final ref = _userRef;
    if (ref == null) return Stream.value(const <GameResult>[]);
    return ref
        .collection(FS.games)
        .orderBy(FS.playedAt, descending: true)
        .limit(limit)
        .snapshots()
        .map((snap) => snap.docs.map(GameResult.fromDoc).toList());
  }

  /// Total de points du joueur, en temps réel (0 si aucune partie jouée).
  Stream<int> watchTotalPoints() {
    final ref = _userRef;
    if (ref == null) return Stream.value(0);
    return ref.snapshots().map(
          (snap) => (snap.data()?[FS.totalPoints] as num?)?.toInt() ?? 0,
        );
  }

  /// Statistiques complètes en temps réel : points + nombre de parties +
  /// taux de réussite (calculés à partir de l'historique, 100 dernières parties).
  Stream<UserStats> watchUserStats() {
    late final StreamController<UserStats> controller;
    StreamSubscription<int>? pointsSub;
    StreamSubscription<List<GameResult>>? gamesSub;
    var points = 0;
    var games = const <GameResult>[];

    void emit() => controller.add(UserStats.fromGames(points, games));

    controller = StreamController<UserStats>(
      onListen: () {
        pointsSub = watchTotalPoints().listen((p) {
          points = p;
          emit();
        }, onError: controller.addError);
        gamesSub = watchHistory().listen((g) {
          games = g;
          emit();
        }, onError: controller.addError);
      },
      onCancel: () async {
        await pointsSub?.cancel();
        await gamesSub?.cancel();
      },
    );
    return controller.stream;
  }

  /// Profil du joueur connecté (nom + total de points), en temps réel.
  /// Renvoie null tant que le document users/{uid} n'existe pas.
  Stream<PlayerProfile?> watchMyProfile() {
    final ref = _userRef;
    if (ref == null) return Stream.value(null);
    return ref
        .snapshots()
        .map((snap) => snap.exists ? PlayerProfile.fromDoc(snap) : null);
  }

  /// Rang du joueur connecté dans le classement, en temps réel.
  Stream<int> watchMyRank() =>
      LeaderboardService(firestore: _db, auth: _auth).watchMyRank();

  /// Crée ou complète le PROFIL du joueur (nom affiché, prénom, nom, email).
  ///
  /// N'écrit JAMAIS de points : total_points et l'historique sont réservés
  /// au Backend. Le champ displayName est utilisé par le classement et par la
  /// notification « nouveau leader » : il doit donc être renseigné.
  Future<void> ensureUserDocument({
    String? firstName,
    String? lastName,
    String? displayName,
  }) async {
    final user = _auth.currentUser;
    if (user == null) {
      throw StateError('Aucun utilisateur connecté.');
    }
    final ref = _db.collection(FS.users).doc(user.uid);
    final snap = await ref.get();
    final existing = (snap.data()?[FS.displayName] as String?)?.trim() ?? '';
    if (snap.exists && existing.isNotEmpty) return; // profil déjà complet

    final full = (displayName ?? '${firstName ?? ''} ${lastName ?? ''}').trim();
    final name = full.isNotEmpty
        ? full
        : ((user.displayName ?? '').trim().isNotEmpty
            ? user.displayName!.trim()
            : 'Joueur');
    final email = user.email;

    await ref.set({
      FS.displayName: name,
      if (firstName != null) FS.firstName: firstName,
      if (lastName != null) FS.lastName: lastName,
      if (email != null) FS.email: email,
    }, SetOptions(merge: true));
  }

  /// Total de points, lecture ponctuelle.
  Future<int> getTotalPoints() async {
    final ref = _userRef;
    if (ref == null) return 0;
    final snap = await ref.get();
    return (snap.data()?[FS.totalPoints] as num?)?.toInt() ?? 0;
  }
}
