import 'dart:async';

import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

import '../core/firestore_paths.dart';

/// Handler FCM quand l'app est en arrière-plan / fermée.
/// Doit être une fonction TOP-LEVEL.
@pragma('vm:entry-point')
Future<void> firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  await Firebase.initializeApp();
  // Android affiche automatiquement les messages de type "notification".
}

/// Notifications : FCM (push distantes) + notifications locales (résultat de partie).
class NotificationService {
  NotificationService._();
  static final NotificationService instance = NotificationService._();

  final FirebaseMessaging _fcm = FirebaseMessaging.instance;
  final FlutterLocalNotificationsPlugin _local = FlutterLocalNotificationsPlugin();

  static const AndroidNotificationChannel _channel = AndroidNotificationChannel(
    'scores_channel',
    'Scores et classement',
    description: 'Résultats de parties, classement et annonces',
    importance: Importance.high,
  );

  StreamSubscription<String>? _tokenSub;
  StreamSubscription<RemoteMessage>? _onMessageSub;
  bool _initialized = false;

  /// À appeler dans main(), APRÈS Firebase.initializeApp() et AVANT runApp().
  Future<void> init() async {
    if (_initialized) return;
    _initialized = true;

    FirebaseMessaging.onBackgroundMessage(firebaseMessagingBackgroundHandler);

    // Permission (iOS + Android 13+)
    await _fcm.requestPermission(alert: true, badge: true, sound: true);

    // Notifications locales
    const initSettings = InitializationSettings(
      android: AndroidInitializationSettings('@mipmap/ic_launcher'),
      iOS: DarwinInitializationSettings(),
    );
    await _local.initialize(initSettings);

    final androidImpl = _local.resolvePlatformSpecificImplementation<
        AndroidFlutterLocalNotificationsPlugin>();
    await androidImpl?.createNotificationChannel(_channel);
    await androidImpl?.requestNotificationsPermission();

    // Message FCM reçu quand l'app est AU PREMIER PLAN -> on l'affiche nous-mêmes
    _onMessageSub = FirebaseMessaging.onMessage.listen((RemoteMessage m) {
      final n = m.notification;
      if (n != null) {
        showLocal(title: n.title ?? 'Notification', body: n.body ?? '');
      }
    });
  }

  /// À appeler APRÈS la connexion (Membre 3) :
  /// enregistre le token FCM de l'appareil dans users/{uid}.fcmToken
  /// (le Backend pourra ainsi envoyer des push ciblées à ce joueur)
  /// et abonne l'appareil au topic général.
  Future<void> registerUserToken() async {
    final uid = FirebaseAuth.instance.currentUser?.uid;
    if (uid == null) return;
    try {
      // ignore: deprecated_member_use
      final token = await _fcm.getToken();
      if (token != null) await _saveToken(uid, token);

      await _tokenSub?.cancel();
      // ignore: deprecated_member_use
      _tokenSub = _fcm.onTokenRefresh.listen((t) => _saveToken(uid, t));

      await _fcm.subscribeToTopic(FS.allPlayersTopic);
    } catch (e) {
      debugPrint('FCM registerUserToken error: $e');
    }
  }

  /// Compatibilité avec l'écran de test de l'équipe (firebase_test_screen.dart).
  /// Même effet que registerUserToken().
  Future<void> saveTokenForCurrentUser() => registerUserToken();

  /// Compatibilité avec l'écran de test : renvoie le token FCM de l'appareil.
  Future<String?> getToken() {
    // ignore: deprecated_member_use
    return _fcm.getToken();
  }

  /// À appeler AVANT la déconnexion : le token ne doit plus recevoir
  /// les notifications de ce compte.
  Future<void> unregisterUserToken() async {
    final uid = FirebaseAuth.instance.currentUser?.uid;
    try {
      // ignore: deprecated_member_use
      final token = await _fcm.getToken();
      if (uid != null && token != null) {
        await FirebaseFirestore.instance.collection(FS.users).doc(uid).set({
          FS.fcmToken: FieldValue.delete(),
        }, SetOptions(merge: true));
      }
      await _tokenSub?.cancel();
    } catch (e) {
      debugPrint('FCM unregisterUserToken error: $e');
    }
  }

  Future<void> _saveToken(String uid, String token) {
    return FirebaseFirestore.instance.collection(FS.users).doc(uid).set({
      FS.fcmToken: token,
    }, SetOptions(merge: true));
  }

  /// Affiche une notification locale immédiate.
  Future<void> showLocal({required String title, required String body}) async {
    const details = NotificationDetails(
      android: AndroidNotificationDetails(
        'scores_channel',
        'Scores et classement',
        channelDescription: 'Résultats de parties, classement et annonces',
        importance: Importance.high,
        priority: Priority.high,
      ),
      iOS: DarwinNotificationDetails(),
    );
    final id = DateTime.now().millisecondsSinceEpoch.remainder(100000);
    await _local.show(id, title, body, details);
  }

  /// Notification locale « partie ratée ».
  ///
  /// Pour une partie RÉUSSIE, la notification « Bravo » est envoyée par la
  /// Cloud Function onGameSaved dès que le Backend enregistre la partie
  /// (inutile d'en afficher une deuxième ici).
  Future<void> notifyGameFailed(String gameName) {
    return showLocal(
      title: 'Dommage…',
      body: 'Tu n\'as pas trouvé cette fois. Retente ta chance sur $gameName !',
    );
  }

  Future<void> dispose() async {
    await _tokenSub?.cancel();
    await _onMessageSub?.cancel();
  }
}
