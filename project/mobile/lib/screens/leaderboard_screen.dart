import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';

import '../models/player.dart';
import '../services/score_service.dart';

/// Classement général, mis à jour en temps réel après chaque partie.
class LeaderboardScreen extends StatelessWidget {
  const LeaderboardScreen({super.key});

  Color? _medal(int rank) {
    switch (rank) {
      case 1:
        return const Color(0xFFFFC107); // or
      case 2:
        return const Color(0xFF9E9E9E); // argent
      case 3:
        return const Color(0xFFCD7F32); // bronze
      default:
        return null;
    }
  }

  @override
  Widget build(BuildContext context) {
    final myUid = FirebaseAuth.instance.currentUser?.uid;

    return Scaffold(
      appBar: AppBar(title: const Text('Classement général')),
      body: StreamBuilder<List<Player>>(
        stream: ScoreService.instance.watchLeaderboard(),
        builder: (context, snap) {
          if (snap.hasError) {
            return Center(child: Text('Erreur : ${snap.error}'));
          }
          if (!snap.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          final players = snap.data!;
          if (players.isEmpty) {
            return const Center(child: Text('Aucun joueur classé pour le moment.'));
          }
          return ListView.builder(
            itemCount: players.length,
            itemBuilder: (context, i) {
              final p = players[i];
              final rank = i + 1;
              final isMe = p.uid == myUid;
              final medal = _medal(rank);
              return Container(
                color: isMe
                    ? Theme.of(context).colorScheme.primaryContainer
                    : null,
                child: ListTile(
                  leading: CircleAvatar(
                    backgroundColor: medal ?? Theme.of(context).colorScheme.surfaceContainerHighest,
                    foregroundColor: medal != null ? Colors.white : null,
                    child: Text('$rank'),
                  ),
                  title: Text(
                    isMe ? '${p.displayName} (moi)' : p.displayName,
                    style: TextStyle(
                      fontWeight: isMe ? FontWeight.bold : FontWeight.normal,
                    ),
                  ),
                  subtitle: Text('${p.gamesPlayed} partie(s)'),
                  trailing: Text(
                    '${p.totalPoints} pts',
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }
}
