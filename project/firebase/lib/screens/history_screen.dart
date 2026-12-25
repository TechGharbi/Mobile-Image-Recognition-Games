import 'package:flutter/material.dart';

import '../models/game_result.dart';
import '../models/user_stats.dart';
import '../services/score_service.dart';

/// Écran « Historique des parties » : jeu joué, date, tentatives, score.
/// Lit users/{uid}/games (écrit par le Backend).
class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  final ScoreService _service = ScoreService();
  late final Stream<List<GameResult>> _history = _service.watchHistory();
  late final Stream<int> _points = _service.watchTotalPoints();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Historique des parties')),
      body: StreamBuilder<List<GameResult>>(
        stream: _history,
        builder: (context, snap) {
          if (snap.hasError) {
            return Center(child: Text('Erreur : ${snap.error}'));
          }
          if (!snap.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          final games = snap.data!;

          return Column(
            children: [
              StreamBuilder<int>(
                stream: _points,
                builder: (context, pts) => _StatsHeader(
                  stats: UserStats.fromGames(pts.data ?? 0, games),
                ),
              ),
              Expanded(
                child: games.isEmpty
                    ? const Center(
                        child: Padding(
                          padding: EdgeInsets.all(24),
                          child: Text(
                            'Aucune partie jouée pour le moment.\nLance un jeu pour commencer !',
                            textAlign: TextAlign.center,
                          ),
                        ),
                      )
                    : ListView.separated(
                        padding: const EdgeInsets.all(12),
                        itemCount: games.length,
                        separatorBuilder: (_, _) => const SizedBox(height: 8),
                        itemBuilder: (context, i) =>
                            _HistoryTile(game: games[i]),
                      ),
              ),
            ],
          );
        },
      ),
    );
  }
}

class _StatsHeader extends StatelessWidget {
  const _StatsHeader({required this.stats});
  final UserStats stats;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    Widget item(String value, String label) => Expanded(
          child: Column(
            children: [
              Text(
                value,
                style: Theme.of(context)
                    .textTheme
                    .titleLarge
                    ?.copyWith(fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 2),
              Text(label, style: Theme.of(context).textTheme.bodySmall),
            ],
          ),
        );

    return Container(
      margin: const EdgeInsets.fromLTRB(12, 12, 12, 0),
      padding: const EdgeInsets.symmetric(vertical: 16),
      decoration: BoxDecoration(
        color: scheme.primaryContainer.withValues(alpha: 0.5),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Row(
        children: [
          item('${stats.totalPoints}', 'Points'),
          item('${stats.gamesPlayed}', 'Parties'),
          item('${stats.successRate}%', 'Réussite'),
        ],
      ),
    );
  }
}

class _HistoryTile extends StatelessWidget {
  const _HistoryTile({required this.game});
  final GameResult game;

  static String _two(int n) => n.toString().padLeft(2, '0');

  static String _formatDate(DateTime? d) {
    if (d == null) return 'Date inconnue';
    final l = d.toLocal();
    return '${_two(l.day)}/${_two(l.month)}/${l.year} '
        '${_two(l.hour)}:${_two(l.minute)}';
  }

  @override
  Widget build(BuildContext context) {
    final color = game.isSuccess ? Colors.green : Colors.redAccent;

    return Card(
      margin: EdgeInsets.zero,
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: color.withValues(alpha: 0.15),
          child: Icon(game.isSuccess ? Icons.check : Icons.close, color: color),
        ),
        title: Text(
          game.gameName,
          style: const TextStyle(fontWeight: FontWeight.w600),
        ),
        subtitle: Text(
          '${_formatDate(game.playedAt)}  •  ${game.attempts} tentative(s)',
        ),
        trailing: Text(
          game.points > 0 ? '+${game.points}' : '0',
          style: TextStyle(
            color: color,
            fontWeight: FontWeight.bold,
            fontSize: 18,
          ),
        ),
      ),
    );
  }
}
