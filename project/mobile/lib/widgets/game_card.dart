
import 'package:flutter/material.dart';
import '../data/mock_data.dart';
import '../screens/challenge_screen.dart';
import '../theme/app_theme.dart';

class GameCard extends StatelessWidget {
  const GameCard(this.index, {super.key});

  final int index;

  static const gameIcons = [
    Icons.local_florist,
    Icons.chair,
    Icons.traffic,
  ];

  @override
  Widget build(BuildContext context) {
    final color = index.isEven ? violet : coral;

    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Material(
        color: Colors.white,
        borderRadius: BorderRadius.circular(24),
        child: ListTile(
          contentPadding: const EdgeInsets.all(16),

          leading: CircleAvatar(
            radius: 28,
            backgroundColor: color,
            child: Icon(
              gameIcons[index],
              color: Colors.white,
            ),
          ),

          title: Text(
            games[index],
            style: const TextStyle(
              fontWeight: FontWeight.bold,
            ),
          ),

          subtitle: Text(
            'Cible : ${targets[index]}',
          ),

          trailing: Icon(
            Icons.play_circle_fill,
            color: color,
            size: 34,
          ),

          onTap: () {
            Navigator.push(
              context,
              MaterialPageRoute(
                builder: (_) => ChallengeScreen(index),
              ),
            );
          },
        ),
      ),
    );
  }
}
