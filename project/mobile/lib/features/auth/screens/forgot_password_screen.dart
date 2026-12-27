import 'package:flutter/material.dart';
import '../services/auth_service.dart';
import '../widgets/auth_field.dart';
import '../widgets/auth_layout.dart';

class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  final formKey = GlobalKey<FormState>();
  final email = TextEditingController();
  final auth = AuthService();
  bool loading = false;

  @override
  void dispose() {
    email.dispose();
    super.dispose();
  }

  Future<void> send() async {
    if (!formKey.currentState!.validate()) return;
    setState(() => loading = true);
    String message;
    try {
      await auth.resetPassword(email.text);
      message = 'Si un compte existe, un lien a été envoyé. Ouvrez-le pour '
          'changer votre mot de passe (vérifiez les spams).';
    } catch (e) {
      message = '$e';
    }
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
    setState(() => loading = false);
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      formKey: formKey,
      title: 'Mot de passe oublié',
      subtitle: 'Entrez votre email pour le réinitialiser.',
      children: [
        AuthField(
          label: 'Email',
          icon: Icons.mail_outline,
          controller: email,
          validator: emailField,
          keyboardType: TextInputType.emailAddress,
        ),
        FilledButton(
            onPressed: loading ? null : send,
            child: Text(loading ? 'Envoi...' : 'Envoyer le lien')),
      ],
    );
  }
}