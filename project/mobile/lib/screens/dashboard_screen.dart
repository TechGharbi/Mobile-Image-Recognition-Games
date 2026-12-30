// import 'package:flutter/material.dart';
// import '../data/mock_data.dart';
// import '../theme/app_theme.dart';
// import '../widgets/game_card.dart';

// class DashboardScreen extends StatelessWidget {
//   const DashboardScreen({super.key});

//   @override
//   Widget build(BuildContext context) {
//     const white = TextStyle(color: Colors.white);
//     return SafeArea(
//       child: ListView(
//         padding: const EdgeInsets.all(20),
//         children: [
//           Container(
//             padding: const EdgeInsets.all(24),
//             decoration: BoxDecoration(
//                 gradient: gradient, borderRadius: BorderRadius.circular(32)),
//             child: const Column(
//               crossAxisAlignment: CrossAxisAlignment.start,
//               children: [
//                 Text('Bienvenue 👋', style: white),
//                 Text(userName,
//                     style: TextStyle(
//                         color: Colors.white,
//                         fontSize: 28,
//                         fontWeight: FontWeight.bold)),
//                 SizedBox(height: 28),
//                 Text('$userPoints points',
//                     style: TextStyle(color: Colors.white, fontSize: 36)),
//                 Text('#$userRank au classement', style: white),
//               ],
//             ),
//           ),
//           const SizedBox(height: 24),
//           const Text('À vous de jouer',
//               style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
//           const SizedBox(height: 12),
//           for (var i = 0; i < games.length; i++) GameCard(i),
//         ],
//       ),
//     );
//   }
// }
import '../features/auth/widgets/user_data.dart';
import 'package:flutter/material.dart';
import '../data/mock_data.dart';
import '../theme/app_theme.dart';
import '../widgets/game_card.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          const Row(
            children: [
              CircleAvatar(
                radius: 28,
                backgroundColor: coral,
                child: Icon(Icons.person, color: Colors.white),
              ),
              SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Bienvenue,'),
                    UserText('displayName',
                        style: TextStyle(
                            fontSize: 24, fontWeight: FontWeight.bold)),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 24),
          Row(
            children: [
              _stat(
                Icons.star_rounded,
                const UserPointsText(
                  style: TextStyle(
                    color: violet,
                    fontSize: 30,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                'Points',
                () {},
              ),
              const SizedBox(width: 12),
              _stat(
                Icons.emoji_events,
                Text(
                  '#$userRank',
                  style: const TextStyle(
                    color: violet,
                    fontSize: 30,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                'Voir le classement',
                () => Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => _ranking()),
                ),
              ),
            ],
          ),
          const SizedBox(height: 24),
          const Text('À vous de jouer',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
          const SizedBox(height: 12),
          for (var i = 0; i < games.length; i++) GameCard(i),
        ],
      ),
    );
  }

  Widget _stat(
      IconData icon,
      Widget value,
      String label,
      VoidCallback onTap,
    ) =>
        Expanded(
          child: Material(
            color: Colors.white,
            borderRadius: BorderRadius.circular(24),
            child: InkWell(
              borderRadius: BorderRadius.circular(24),
              onTap: onTap,
              child: Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  children: [
                    Icon(icon, color: coral, size: 30),
                    value,
                    Text(label, textAlign: TextAlign.center),
                  ],
                ),
              ),
            ),
          ),
        );

  Widget _ranking() => Scaffold(
        appBar: AppBar(title: const Text('Classement')),
        body: ListView(
          children: [
            for (var i = 0; i < leaders.length; i++)
              ListTile(
                leading: CircleAvatar(child: Text('${i + 1}')),
                title: Text('${leaders[i]['displayName']}'),
                trailing: Text('${leaders[i]['total_points']} pts'),
              ),
          ],
        ),
      );
}