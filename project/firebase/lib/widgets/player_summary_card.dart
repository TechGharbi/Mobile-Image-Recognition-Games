import 'package:flutter/material.dart';

import '../models/player_profile.dart';
import '../models/user_stats.dart';
import '../services/score_service.dart';

/// Carte d'accueil : "Bienvenue, nom complet", points et classement.
/// À intégrer directement dans l'écran principal.
class PlayerSummaryCard extends StatefulWidget {
  const PlayerSummaryCard({super.key});

  @override
  State<PlayerSummaryCard> createState() => _PlayerSummaryCardState();
}

class _PlayerSummaryCardState extends State<PlayerSummaryCard> {
  final ScoreService _service = ScoreService.instance;
  late final Stream<PlayerProfile?> _profile = _service.watchMyProfile();
  late final Stream<int> _rank = _service.watchMyRank();
  late final Stream<UserStats> _stats = _service.watchUserStats();

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<PlayerProfile?>(
      stream: _profile,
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
                      stream: _rank,
                      builder: (context, rankSnap) {
                        final rank = rankSnap.data ?? 0;
                        return _Stat(
                          icon: Icons.emoji_events,
                          value: rank > 0 ? '#$rank' : '-',
                          label: 'classement',
                        );
                      },
                    ),
                    StreamBuilder<UserStats>(
                      stream: _stats,
                      builder: (context, statsSnap) {
                        return _Stat(
                          icon: Icons.videogame_asset,
                          value: '${statsSnap.data?.gamesPlayed ?? 0}',
                          label: 'parties',
                        );
                      },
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
