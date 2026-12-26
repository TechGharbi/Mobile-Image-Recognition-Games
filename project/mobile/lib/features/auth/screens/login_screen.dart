import 'package:flutter/material.dart';
import '../../../screens/main_screen.dart';
import '../widgets/auth_field.dart';
import '../widgets/auth_layout.dart';
import 'forgot_password_screen.dart';
import 'register_screen.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final formKey = GlobalKey<FormState>();

  void open(Widget page) =>
      Navigator.push(context, MaterialPageRoute(builder: (_) => page));

  void login() {
    if (!formKey.currentState!.validate()) return;
    // TODO : connexion Firebase Authentication
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (_) => const MainScreen()),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      formKey: formKey,
      title: 'Connexion',
      subtitle: 'Explorez, photographiez, gagnez.',
      children: [
        const AuthField(
            label: 'Email',
            icon: Icons.mail_outline,
            validator: emailField,
            keyboardType: TextInputType.emailAddress),
        const AuthField(
            label: 'Mot de passe',
            icon: Icons.lock_outline,
            isPassword: true),
        TextButton(
            onPressed: () => open(const ForgotPasswordScreen()),
            child: const Text('Mot de passe oublié ?')),
        FilledButton(onPressed: login, child: const Text('Se connecter')),
        TextButton(
            onPressed: () => open(const RegisterScreen()),
            child: const Text('Créer un compte')),
      ],
    );
  }
}
