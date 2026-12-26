import 'package:flutter/material.dart';
import '../../../theme/app_theme.dart';

class AuthLayout extends StatelessWidget {
  const AuthLayout({
    super.key,
    required this.title,
    required this.subtitle,
    required this.formKey,
    required this.children,
  });

  final String title;
  final String subtitle;
  final GlobalKey<FormState> formKey;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(),
      body: SafeArea(
        child: Align(
          alignment: Alignment.topCenter,
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: Form(
                key: formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const Center(
  child: Stack(
    alignment: Alignment.center,
    children: [
      Icon(Icons.crop_free, size: 100, color: violet),
      Icon(Icons.local_florist, size: 44, color: violet),
    ],
  ),
),
// Center(
//   child: Container(
//     padding: const EdgeInsets.all(20),
//     decoration: BoxDecoration(
//       color: coral,
//       borderRadius: BorderRadius.circular(24),
//     ),
//     child: const Icon(Icons.photo_camera, size: 46, color: violet),
//   ),
// ),
                    const SizedBox(height: 20),
                    Text(title,
                        textAlign: TextAlign.center,
                        style: theme.textTheme.headlineMedium?.copyWith(
                            fontWeight: FontWeight.bold, color: violet)),
                    const SizedBox(height: 8),
                    Text(subtitle, textAlign: TextAlign.center),
                    const SizedBox(height: 28),
                    ...children,
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
