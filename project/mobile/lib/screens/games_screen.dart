import 'package:flutter/material.dart';
import '../data/mock_data.dart';
import '../widgets/game_card.dart';

class GamesScreen extends StatelessWidget {
  const GamesScreen({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Jeux')),
        body: ListView(
          padding: const EdgeInsets.all(20),
          children: [for (var i = 0; i < games.length; i++) GameCard(i)],
        ),
      );
}
