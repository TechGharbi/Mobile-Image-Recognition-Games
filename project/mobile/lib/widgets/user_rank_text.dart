import 'package:flutter/material.dart';

import '../services/score_service.dart';

/// Rang réel du joueur connecté, lu dans Firestore.
class UserRankText extends StatefulWidget {
  const UserRankText({super.key, this.style});

  final TextStyle? style;

  @override
  State<UserRankText> createState() => _UserRankTextState();
}

class _UserRankTextState extends State<UserRankText> {
  late final Stream<int> _rank = ScoreService().watchMyRank();

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<int>(
      stream: _rank,
      builder: (context, snapshot) => Text(
        snapshot.hasError
            ? '-'
            : (snapshot.hasData ? '#${snapshot.data}' : '...'),
        style: widget.style,
      ),
    );
  }
}