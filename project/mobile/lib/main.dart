import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import 'features/auth/screens/login_screen.dart';
import 'screens/main_screen.dart';
import 'theme/app_theme.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  await Firebase.initializeApp();

  if (kDebugMode) {
    final String emulatorHost;

    if (kIsWeb) {
      emulatorHost = '127.0.0.1';
    } else if (defaultTargetPlatform == TargetPlatform.android) {
      emulatorHost = '10.0.2.2';
    } else {
      emulatorHost = '127.0.0.1';
    }

    await FirebaseAuth.instance.useAuthEmulator(
      emulatorHost,
      9099,
    );

    FirebaseFirestore.instance.useFirestoreEmulator(
      emulatorHost,
      8080,
    );
  }

  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({
    super.key,
    this.authStateChanges,
  });

  final Stream<User?>? authStateChanges;

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: appTheme,
      home: StreamBuilder<User?>(
        stream: authStateChanges ??
            FirebaseAuth.instance.authStateChanges(),
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Scaffold(
              body: Center(child: CircularProgressIndicator()),
            );
          }

          if (snapshot.hasData) {
            return const MainScreen();
          }

          return const LoginScreen();
        },
      ),
    );
  }
}
