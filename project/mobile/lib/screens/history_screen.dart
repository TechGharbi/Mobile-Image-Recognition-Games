import 'package:flutter/material.dart';

import '../models/game_result.dart';
import '../services/score_service.dart';

/// Historique des parties : jeu, date, tentatives, score.
class HistoryScreen extends StatelessWidget {
  const HistoryScreen({super.key});

  String _formatDate(DateTime d) {
    String two(int n) => n.toString().padLeft(2, '0');
    return '${two(d.day)}/${two(d.month)}/${d.year} à ${two(d.hour)}:${two(d.minute)}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Historique des parties')),
      body: StreamBuilder<List<GameResult>>(
        stream: ScoreService.instance.watchHistory(),
        builder: (context, snap) {
          if (snap.hasError) {
            return Center(child: Text('Erreur : ${snap.error}'));
          }
          if (!snap.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          final games = snap.data!;
          if (games.isEmpty) {
            return const Center(child: Text('Aucune partie jouée pour le moment.'));
          }
          return ListView.separated(
            itemCount: games.length,
            separatorBuilder: (_, __) => const Divider(height: 1),
            itemBuilder: (context, i) {
              final g = games[i];
              return ListTile(
                leading: Icon(
                  g.success ? Icons.check_circle : Icons.cancel,
                  color: g.success ? Colors.green : Colors.red,
                ),
                title: Text(g.gameName),
                subtitle: Text(
                  '${_formatDate(g.date)}\n'
                  '${g.attempts} tentative${g.attempts > 1 ? 's' : ''}',
                ),
                isThreeLine: true,
                trailing: Text(
                  '+${g.score} pts',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              );
            },
          );
        },
      ),
    );
  }
}
