import 'package:flutter/material.dart';
import 'dashboard_screen.dart';
import 'games_screen.dart';
import 'history_screen.dart';
import 'leaderboard_screen.dart';
import 'profile_screen.dart';

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  int index = 0;

  @override
  Widget build(BuildContext context) {
    final pages = [
      const DashboardScreen(),
      const GamesScreen(),
      const HistoryScreen(),
      const LeaderboardScreen(),
      const ProfileScreen(),
    ];
    const items = {
      'Accueil': Icons.home_rounded,
      'Jeux': Icons.sports_esports,
      'Historique': Icons.history,
      'Top': Icons.emoji_events,
      'Profil': Icons.person,
    };
    return Scaffold(
      body: pages[index],
      bottomNavigationBar: NavigationBar(
        selectedIndex: index,
        onDestinationSelected: (i) => setState(() => index = i),
        destinations: [
          for (final e in items.entries)
            NavigationDestination(icon: Icon(e.value), label: e.key),
        ],
      ),
    );
  }
}