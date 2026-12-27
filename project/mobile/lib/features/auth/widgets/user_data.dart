import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';

/// Affiche un champ du profil de l'utilisateur connecté.
class UserText extends StatelessWidget {
  const UserText(this.field, {super.key, this.style});

  final String field;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    final uid = FirebaseAuth.instance.currentUser?.uid;
    if (uid == null) return const SizedBox.shrink();
    return StreamBuilder(
      stream:
      FirebaseFirestore.instance.collection('users').doc(uid).snapshots(),
      builder: (context, snapshot) {
        final data = snapshot.data?.data();
        var value = data?[field] as String? ?? '—';
        if (field == 'displayName') {
          final fullName =
          '${data?['firstName'] ?? ''} ${data?['lastName'] ?? ''}'.trim();
          if (fullName.isNotEmpty) value = fullName;
        }
        return Text(value, style: style);
      },
    );
  }
}