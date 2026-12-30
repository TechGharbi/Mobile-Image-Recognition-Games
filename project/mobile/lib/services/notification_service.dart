import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

/// Notification locale à la fin d'une partie.
class NotificationService {
  static bool enabled = true;
  static final _plugin = FlutterLocalNotificationsPlugin();
  static bool _ready = false;

  static Future<void> showGameResult({
    required bool won,
    required String gameName,
    int points = 0,
  }) async {
    if (!enabled || kIsWeb) return;
    try {
      if (!_ready) {
        await _plugin.initialize(const InitializationSettings(
          android: AndroidInitializationSettings('@mipmap/ic_launcher'),
        ));
        await _plugin
            .resolvePlatformSpecificImplementation<
                AndroidFlutterLocalNotificationsPlugin>()
            ?.requestNotificationsPermission();
        _ready = true;
      }
      await _plugin.show(
        DateTime.now().millisecondsSinceEpoch.remainder(100000),
        won ? 'Bravo !' : 'Dommage…',
        won ? '+$points points : $gameName' : 'Retente ta chance : $gameName',
        const NotificationDetails(
          android: AndroidNotificationDetails(
            'scores_channel',
            'Scores et classement',
            importance: Importance.high,
            priority: Priority.high,
          ),
        ),
      );
    } catch (e) {
      debugPrint('Erreur notification : $e');
    }
  }
}