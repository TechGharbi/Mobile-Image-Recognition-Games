import 'package:flutter/material.dart';
import '../services/auth_service.dart';
import '../widgets/auth_field.dart';
import '../widgets/auth_layout.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final formKey = GlobalKey<FormState>();
  final lastName = TextEditingController();
  final firstName = TextEditingController();
  final email = TextEditingController();
  final password = TextEditingController();
  final auth = AuthService();
  bool loading = false;

  @override
  void dispose() {
    lastName.dispose();
    firstName.dispose();
    email.dispose();
    password.dispose();
    super.dispose();
  }

  Future<void> register() async {
    if (!formKey.currentState!.validate()) return;
    setState(() => loading = true);
    try {
      await auth.signUp(
        firstName: firstName.text,
        lastName: lastName.text,
        email: email.text,
        password: password.text,
      );
      // Revenir à la racine : main.dart y affiche l'application.
      if (mounted) Navigator.popUntil(context, (route) => route.isFirst);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('$e')));
      setState(() => loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      formKey: formKey,
      title: 'Créer un compte',
      subtitle: 'Rejoignez le jeu et entrez dans le classement.',
      children: [
        AuthField(
            label: 'Nom', icon: Icons.person_outline, controller: lastName),
        AuthField(
            label: 'Prénom', icon: Icons.badge_outlined, controller: firstName),
        AuthField(
          label: 'Email',
          icon: Icons.mail_outline,
          controller: email,
          validator: emailField,
          keyboardType: TextInputType.emailAddress,
        ),
        AuthField(
          label: 'Mot de passe',
          icon: Icons.lock_outline,
          isPassword: true,
          controller: password,
          validator: passwordField,
        ),
        AuthField(
          label: 'Confirmer le mot de passe',
          icon: Icons.lock_outline,
          isPassword: true,
          validator: (v) => v == password.text
              ? null
              : 'Les mots de passe sont différents',
        ),
        FilledButton(
            onPressed: loading ? null : register,
            child: Text(loading ? 'Création...' : 'Créer un compte')),
      ],
    );
  }
}