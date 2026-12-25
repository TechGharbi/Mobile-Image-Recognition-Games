import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import 'screens/firebase_test_screen.dart';
import 'services/notification_service.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // 1. Firebase (lit android/app/google-services.json sur Android)
  await Firebase.initializeApp();

  // 2. Notifications : permission, canal, écoute des messages FCM.
  //    Si quelque chose échoue ici, l'app doit quand même démarrer.
  try {
    await NotificationService.instance.init();
  } catch (e) {
    debugPrint('NotificationService.init a échoué : $e');
  }

  // 3. Dès qu'un utilisateur est connecté (y compris au redémarrage de l'app),
  //    on enregistre le token FCM dans users/{uid}.fcmToken.
  FirebaseAuth.instance.authStateChanges().listen((user) {
    if (user != null) {
      NotificationService.instance.registerUserToken();
    }
  });

  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Projet TP',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      // Écran de test du module Firebase (Membre 6).
      // À remplacer par l'écran d'accueil de l'équipe à l'intégration.
      home: const FirebaseTestScreen(),
    );
  }
}