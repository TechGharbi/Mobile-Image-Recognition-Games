import 'package:flutter/material.dart';
import '../widgets/auth_field.dart';
import '../widgets/auth_layout.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final formKey = GlobalKey<FormState>();
  final password = TextEditingController();

  @override
  void dispose() {
    password.dispose();
    super.dispose();
  }

  void register() {
    if (!formKey.currentState!.validate()) return;
    // TODO : créer le compte dans Firebase et enregistrer nom, prénom, email
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Démo : formulaire valide')),
    );
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      formKey: formKey,
      title: 'Créer un compte',
      subtitle: 'Rejoignez le jeu et entrez dans le classement.',
      children: [
        const AuthField(label: 'Nom', icon: Icons.person_outline),
        const AuthField(label: 'Prénom', icon: Icons.badge_outlined),
        const AuthField(
          label: 'Email',
          icon: Icons.mail_outline,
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
            onPressed: register, child: const Text('Créer un compte')),
      ],
    );
  }
}
