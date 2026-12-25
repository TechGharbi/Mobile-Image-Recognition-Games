import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';

import '../models/leaderboard_entry.dart';
import '../services/leaderboard_service.dart';

/// Écran « Classement général » : mis à jour en temps réel.
/// Lit la collection users triée par total_points.
class LeaderboardScreen extends StatefulWidget {
  const LeaderboardScreen({super.key});

  @override
  State<LeaderboardScreen> createState() => _LeaderboardScreenState();
}

class _LeaderboardScreenState extends State<LeaderboardScreen> {
  final LeaderboardService _service = LeaderboardService();
  late final Stream<List<LeaderboardEntry>> _top = _service.watchTop(limit: 50);
  late final Stream<int> _myRank = _service.watchMyRank();

  @override
  Widget build(BuildContext context) {
    final myUid = FirebaseAuth.instance.currentUser?.uid;

    return Scaffold(
      appBar: AppBar(title: const Text('Classement général')),
      body: Column(
        children: [
          Expanded(
            child: StreamBuilder<List<LeaderboardEntry>>(
              stream: _top,
              builder: (context, snap) {
                if (snap.hasError) {
                  return Center(child: Text('Erreur : ${snap.error}'));
                }
                if (!snap.hasData) {
                  return const Center(child: CircularProgressIndicator());
                }
                final entries = snap.data!;
                if (entries.isEmpty) {
                  return const Center(child: Text('Aucun joueur classé.'));
                }

                // Rang avec égalités : mêmes points => même rang
                final ranks = <int>[];
                for (var i = 0; i < entries.length; i++) {
                  if (i > 0 && entries[i].points == entries[i - 1].points) {
                    ranks.add(ranks[i - 1]);
                  } else {
                    ranks.add(i + 1);
                  }
                }

                return ListView.separated(
                  padding: const EdgeInsets.all(12),
                  itemCount: entries.length,
                  separatorBuilder: (_, _) => const SizedBox(height: 8),
                  itemBuilder: (context, i) => _LeaderTile(
                    rank: ranks[i],
                    entry: entries[i],
                    isMe: entries[i].uid == myUid,
                  ),
                );
              },
            ),
          ),
          // Barre « mon rang » toujours visible, même hors du top 50
          StreamBuilder<int>(
            stream: _myRank,
            builder: (context, snap) {
              if (!snap.hasData) return const SizedBox.shrink();
              final scheme = Theme.of(context).colorScheme;
              final rank = snap.data!;
              return Container(
                width: double.infinity,
                padding:
                    const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
                color: scheme.primaryContainer,
                child: SafeArea(
                  top: false,
                  child: Text(
                    'Ton classement : $rank${rank == 1 ? 'er' : 'e'}',
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      fontSize: 16,
                    ),
                  ),
                ),
              );
            },
          ),
        ],
      ),
    );
  }
}

class _LeaderTile extends StatelessWidget {
  const _LeaderTile({
    required this.rank,
    required this.entry,
    required this.isMe,
  });

  final int rank;
  final LeaderboardEntry entry;
  final bool isMe;

  Color? get _medal => switch (rank) {
        1 => const Color(0xFFFFC107), // or
        2 => const Color(0xFFB0BEC5), // argent
        3 => const Color(0xFFCD7F32), // bronze
        _ => null,
      };

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final medal = _medal;

    return Card(
      margin: EdgeInsets.zero,
      color: isMe ? scheme.primaryContainer : null,
      child: ListTile(
        leading: medal != null
            ? Icon(Icons.emoji_events, color: medal, size: 34)
            : CircleAvatar(
                radius: 16,
                backgroundColor: scheme.surfaceContainerHighest,
                child: Text('$rank', style: const TextStyle(fontSize: 13)),
              ),
        title: Text(
          isMe ? '${entry.name} (toi)' : entry.name,
          style: TextStyle(fontWeight: isMe ? FontWeight.bold : FontWeight.w500),
        ),
        trailing: Text(
          '${entry.points} pts',
          style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
        ),
      ),
    );
  }
}
