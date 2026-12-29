import 'package:flutter/material.dart';

String? requiredField(String? v) =>
    (v == null || v.trim().isEmpty) ? 'Ce champ est obligatoire' : null;

String? emailField(String? v) =>
    RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(v?.trim() ?? '')
        ? null
        : 'Entrez un email valide';

String? passwordField(String? v) =>
    (v ?? '').length >= 6 ? null : 'Au moins 6 caractères';

class AuthField extends StatefulWidget {
  const AuthField({
    super.key,
    required this.label,
    required this.icon,
    this.controller,
    this.validator = requiredField,
    this.isPassword = false,
    this.keyboardType,
  });

  final String label;
  final IconData icon;
  final TextEditingController? controller;
  final String? Function(String?) validator;
  final bool isPassword;
  final TextInputType? keyboardType;

  @override
  State<AuthField> createState() => _AuthFieldState();
}

class _AuthFieldState extends State<AuthField> {
  bool hidden = true;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: TextFormField(
        controller: widget.controller,
        validator: widget.validator,
        keyboardType: widget.keyboardType,
        obscureText: widget.isPassword && hidden,
        decoration: InputDecoration(
          labelText: widget.label,
          prefixIcon: Icon(widget.icon),
          suffixIcon: widget.isPassword
              ? IconButton(
                  tooltip: hidden ? 'Afficher' : 'Masquer',
                  icon: Icon(hidden ? Icons.visibility : Icons.visibility_off),
                  onPressed: () => setState(() => hidden = !hidden),
                )
              : null,
        ),
      ),
    );
  }
}
