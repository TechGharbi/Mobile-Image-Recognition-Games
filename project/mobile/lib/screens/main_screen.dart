// import 'package:flutter/material.dart';
// import '../data/mock_data.dart';
// import '../features/auth/screens/login_screen.dart';
// import 'dashboard_screen.dart';
// import 'games_screen.dart';

// class MainScreen extends StatefulWidget {
//   const MainScreen({super.key});

//   @override
//   State<MainScreen> createState() => _MainScreenState();
// }

// class _MainScreenState extends State<MainScreen> {
//   int index = 0;

//   Widget list(String title, List<Widget> children) => Scaffold(
//       appBar: AppBar(title: Text(title)), body: ListView(children: children));

//   @override
//   Widget build(BuildContext context) {
//     final pages = [
//       const DashboardScreen(),
//       const GamesScreen(),
//       // Écrans temporaires : à remplacer par ceux du Membre 6
//       list('Historique', [
//         for (final h in history)
//           ListTile(
//             title: Text('${h['game_name']}'),
//             subtitle: Text('${h['played_at']} · ${h['attempts']} essai(s)'),
//             trailing: Text('+${h['points']}'),
//           ),
//       ]),
//       list('Classement', [
//         for (var i = 0; i < leaders.length; i++)
//           ListTile(
//             leading: CircleAvatar(child: Text('${i + 1}')),
//             title: Text('${leaders[i]['displayName']}'),
//             trailing: Text('${leaders[i]['total_points']} pts'),
//           ),
//       ]),
//       list('Profil', [
//         const ListTile(leading: Icon(Icons.person), title: Text(userName)),
//         ListTile(
//           leading: const Icon(Icons.logout),
//           title: const Text('Se déconnecter'),
//           onTap: () => Navigator.pushAndRemoveUntil(
//               context,
//               MaterialPageRoute(builder: (_) => const LoginScreen()),
//               (_) => false),
//         ),
//       ]),
//     ];
//     const items = {
//       'Accueil': Icons.home_rounded,
//       'Jeux': Icons.sports_esports,
//       'Historique': Icons.history,
//       'Top': Icons.emoji_events,
//       'Profil': Icons.person,
//     };
//     return Scaffold(
//       body: pages[index],
//       bottomNavigationBar: NavigationBar(
//         selectedIndex: index,
//         onDestinationSelected: (i) => setState(() => index = i),
//         destinations: [
//           for (final e in items.entries)
//             NavigationDestination(icon: Icon(e.value), label: e.key),
//         ],
//       ),
//     );
//   }
// }


import 'package:flutter/material.dart';
import '../data/mock_data.dart';
import 'dashboard_screen.dart';
import 'games_screen.dart';
import 'profile_screen.dart';

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  int index = 0;

  Widget list(String title, List<Widget> children) => Scaffold(
      appBar: AppBar(title: Text(title)), body: ListView(children: children));

  @override
  Widget build(BuildContext context) {
    final pages = [
      const DashboardScreen(),
      const GamesScreen(),
      // Écrans temporaires : à remplacer par ceux du Membre 6
      list('Historique', [
        for (final h in history)
          ListTile(
            title: Text('${h['game_name']}'),
            subtitle: Text('${h['played_at']} · ${h['attempts']} essai(s)'),
            trailing: Text('+${h['points']}'),
          ),
      ]),
      const ProfileScreen(),
    ];
    const items = {
      'Accueil': Icons.home_rounded,
      'Jeux': Icons.sports_esports,
      'Historique': Icons.history,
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
