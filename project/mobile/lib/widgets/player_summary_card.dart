import 'package:flutter/material.dart';

import '../models/player.dart';
import '../services/score_service.dart';

/// Carte d'accueil : "Bienvenue <nom complet>", points et classement.
/// À intégrer directement dans l'écran principal.
class PlayerSummaryCard extends StatelessWidget {
  const PlayerSummaryCard({super.key});

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<Player?>(
      stream: ScoreService.instance.watchMyProfile(),
      builder: (context, snap) {
        final p = snap.data;
        return Card(
          margin: const EdgeInsets.all(16),
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Bienvenue, ${p?.displayName ?? '...'} 👋',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                const SizedBox(height: 16),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: [
                    _Stat(
                      icon: Icons.star,
                      value: '${p?.totalPoints ?? 0}',
                      label: 'points',
                    ),
                    StreamBuilder<int>(
                      stream: ScoreService.instance.watchMyRank(),
                      builder: (context, rankSnap) {
                        final rank = rankSnap.data ?? 0;
                        return _Stat(
                          icon: Icons.emoji_events,
                          value: rank > 0 ? '#$rank' : '-',
                          label: 'classement',
                        );
                      },
                    ),
                    _Stat(
                      icon: Icons.videogame_asset,
                      value: '${p?.gamesPlayed ?? 0}',
                      label: 'parties',
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}

class _Stat extends StatelessWidget {
  final IconData icon;
  final String value;
  final String label;
  const _Stat({required this.icon, required this.value, required this.label});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Icon(icon, size: 28),
        const SizedBox(height: 4),
        Text(value, style: Theme.of(context).textTheme.headlineSmall),
        Text(label, style: Theme.of(context).textTheme.bodySmall),
      ],
    );
  }
}
