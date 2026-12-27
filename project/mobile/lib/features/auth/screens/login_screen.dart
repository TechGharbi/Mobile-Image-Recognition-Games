import 'package:flutter/material.dart';
import '../services/auth_service.dart';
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
  final email = TextEditingController();
  final password = TextEditingController();
  final auth = AuthService();
  bool loading = false;

  @override
  void dispose() {
    email.dispose();
    password.dispose();
    super.dispose();
  }

  void open(Widget page) =>
      Navigator.push(context, MaterialPageRoute(builder: (_) => page));

  Future<void> login() async {
    if (!formKey.currentState!.validate()) return;
    setState(() => loading = true);
    try {
      await auth.login(email.text, password.text);
      // main.dart affiche automatiquement l'application.
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('$e')));
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      formKey: formKey,
      title: 'Connexion',
      subtitle: 'Explorez, photographiez, gagnez.',
      children: [
        AuthField(
            label: 'Email',
            icon: Icons.mail_outline,
            controller: email,
            validator: emailField,
            keyboardType: TextInputType.emailAddress),
        AuthField(
            label: 'Mot de passe',
            icon: Icons.lock_outline,
            controller: password,
            isPassword: true),
        TextButton(
            onPressed: () => open(const ForgotPasswordScreen()),
            child: const Text('Mot de passe oublié ?')),
        FilledButton(
            onPressed: loading ? null : login,
            child: Text(loading ? 'Connexion...' : 'Se connecter')),
        TextButton(
            onPressed: () => open(const RegisterScreen()),
            child: const Text('Créer un compte')),
      ],
    );
  }
}