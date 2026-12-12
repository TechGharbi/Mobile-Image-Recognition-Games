import 'dart:async';

import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

/// Handler appelé quand l'app est en arrière-plan / fermée.
/// Doit être une fonction TOP-LEVEL.
@pragma('vm:entry-point')
Future<void> firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  await Firebase.initializeApp();
  debugPrint('FCM (background) : ${message.notification?.title}');
}

/// Notifications : Firebase Cloud Messaging (push) + notifications locales
/// (pour afficher aussi les messages reçus quand l'app est ouverte).
class NotificationService {
  NotificationService._();
  static final NotificationService instance = NotificationService._();

  static const String topicAllPlayers = 'all_players';

  static const AndroidNotificationChannel _channel = AndroidNotificationChannel(
    'game_channel', // même id que dans AndroidManifest.xml
    'Jeux et classement',
    description: 'Résultats des parties et changements de classement',
    importance: Importance.high,
  );

  final FirebaseMessaging _fcm = FirebaseMessaging.instance;
  final FlutterLocalNotificationsPlugin _local =
      FlutterLocalNotificationsPlugin();

  bool _initialized = false;

  /// À appeler une fois au démarrage (après Firebase.initializeApp).
  Future<void> init() async {
    if (_initialized) return;
    _initialized = true;

    // 1) Permission (iOS + Android 13+)
    final settings = await _fcm.requestPermission(
      alert: true,
      badge: true,
      sound: true,
    );
    debugPrint('Permission notifications : ${settings.authorizationStatus}');

    // 2) Notifications locales + canal Android
    const initSettings = InitializationSettings(
      android: AndroidInitializationSettings('@mipmap/ic_launcher'),
      iOS: DarwinInitializationSettings(),
    );
    await _local.initialize(initSettings);
    await _local
        .resolvePlatformSpecificImplementation<
            AndroidFlutterLocalNotificationsPlugin>()
        ?.createNotificationChannel(_channel);

    // iOS : afficher aussi la bannière quand l'app est au premier plan
    await _fcm.setForegroundNotificationPresentationOptions(
      alert: true,
      badge: true,
      sound: true,
    );

    // 3) Message reçu app ouverte -> on l'affiche nous-mêmes (Android)
    FirebaseMessaging.onMessage.listen((RemoteMessage m) {
      final n = m.notification;
      if (n == null) return;
      showLocal(title: n.title ?? 'Notification', body: n.body ?? '');
    });

    // 4) Abonnement au topic général + token de l'appareil
    if (!kIsWeb) {
      await _fcm.subscribeToTopic(topicAllPlayers);
    }
    await saveTokenForCurrentUser();
    _fcm.onTokenRefresh.listen(_saveToken);
    FirebaseAuth.instance.authStateChanges().listen((user) {
      if (user != null) saveTokenForCurrentUser();
    });
  }

  Future<String?> getToken() => _fcm.getToken();

  /// Enregistre le token FCM dans users/{uid} pour pouvoir cibler ce joueur.
  Future<void> saveTokenForCurrentUser() async {
    final token = await _fcm.getToken();
    if (token != null) await _saveToken(token);
  }

  Future<void> _saveToken(String token) async {
    final user = FirebaseAuth.instance.currentUser;
    if (user == null) return;
    await FirebaseFirestore.instance.collection('users').doc(user.uid).set(
      {'fcmToken': token, 'fcmUpdatedAt': FieldValue.serverTimestamp()},
      SetOptions(merge: true),
    );
  }

  /// Affiche une notification locale (ex: "Bravo, +10 points !").
  Future<void> showLocal({required String title, required String body}) {
    return _local.show(
      DateTime.now().millisecondsSinceEpoch.remainder(100000),
      title,
      body,
      NotificationDetails(
        android: AndroidNotificationDetails(
          _channel.id,
          _channel.name,
          channelDescription: _channel.description,
          importance: Importance.high,
          priority: Priority.high,
        ),
        iOS: const DarwinNotificationDetails(),
      ),
    );
  }
}
