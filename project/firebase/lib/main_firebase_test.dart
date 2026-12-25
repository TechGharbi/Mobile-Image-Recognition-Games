import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/material.dart';

// Fichier généré par la commande :  flutterfire configure
import 'firebase_options.dart';
import 'screens/firebase_test_screen.dart';
import 'services/notification_service.dart';

/// Point d'entrée de TEST (n'écrase pas le main.dart du projet) :
///   flutter run -t lib/main_firebase_test.dart
///
/// Dans le vrai main.dart, reprenez les 4 lignes marquées [A COPIER].
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // [A COPIER]
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  FirebaseMessaging.onBackgroundMessage(firebaseMessagingBackgroundHandler);
  await NotificationService.instance.init();

  runApp(
    MaterialApp(
      title: 'Test Firebase',
      theme: ThemeData(colorSchemeSeed: Colors.green, useMaterial3: true),
      home: const FirebaseTestScreen(),
    ),
  );
}
