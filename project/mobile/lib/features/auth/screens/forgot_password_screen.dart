import 'package:flutter/material.dart';
import '../widgets/auth_field.dart';
import '../widgets/auth_layout.dart';

class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  final formKey = GlobalKey<FormState>();

  void send() {
    if (!formKey.currentState!.validate()) return;
    // TODO : envoyer l'email de réinitialisation avec Firebase
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Démo : aucun email envoyé pour le moment')),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      formKey: formKey,
      title: 'Mot de passe oublié',
      subtitle: 'Entrez votre email pour le réinitialiser.',
      children: [
        const AuthField(
          label: 'Email',
          icon: Icons.mail_outline,
          validator: emailField,
          keyboardType: TextInputType.emailAddress,
        ),
        FilledButton(onPressed: send, child: const Text('Envoyer le lien')),
      ],
    );
  }
}
