
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';

/// Affiche un champ du profil de l'utilisateur connecte.
class UserText extends StatelessWidget {
  const UserText(this.field, {super.key, this.style});

  final String field;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    final uid = FirebaseAuth.instance.currentUser?.uid;

    if (uid == null) {
      return const SizedBox.shrink();
    }

    return StreamBuilder<DocumentSnapshot<Map<String, dynamic>>>(
      stream: FirebaseFirestore.instance
          .collection('users')
          .doc(uid)
          .snapshots(),
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return Text('Erreur de chargement', style: style);
        }

        if (!snapshot.hasData) {
          return Text('...', style: style);
        }

        final data = snapshot.data?.data();

        var value = data?[field]?.toString() ?? '-';

        if (field == 'displayName') {
          final fullName =
              '${data?['firstName'] ?? ''} ${data?['lastName'] ?? ''}'
                  .trim();

          if (fullName.isNotEmpty) {
            value = fullName;
          }
        }

        return Text(value, style: style);
      },
    );
  }
}

/// Affiche le nombre de points en temps reel depuis Firestore.
class UserPointsText extends StatelessWidget {
  const UserPointsText({super.key, this.style});

  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    final uid = FirebaseAuth.instance.currentUser?.uid;

    debugPrint('POINTS DEBUG UID: $uid');
    debugPrint(
      'POINTS DEBUG PROJECT: '
      '${FirebaseFirestore.instance.app.options.projectId}',
    );

    if (uid == null) {
      return Text('0', style: style);
    }

    return StreamBuilder<DocumentSnapshot<Map<String, dynamic>>>(
      stream: FirebaseFirestore.instance
          .collection('users')
          .doc(uid)
          .snapshots(),
      builder: (context, snapshot) {
        // Diagnostic temporaire
        debugPrint(
          'POINTS CONNECTION: ${snapshot.connectionState}',
        );
        debugPrint('POINTS ERROR: ${snapshot.error}');
        debugPrint('POINTS HAS DATA: ${snapshot.hasData}');
        debugPrint(
          'POINTS DATA: ${snapshot.data?.data()}',
        );

        if (snapshot.hasError) {
          return Text('-', style: style);
        }

        if (!snapshot.hasData) {
          return Text('...', style: style);
        }

        final data = snapshot.data?.data();
        final rawPoints = data?['total_points'];

        final points = rawPoints is num ? rawPoints.toInt() : 0;

        debugPrint('POINTS DISPLAYED: $points');

        return Text('$points', style: style);
      },
    );
  }
}
