import '../features/auth/widgets/user_data.dart';
import 'package:flutter/material.dart';
import '../data/mock_data.dart';
import '../features/auth/services/auth_service.dart';
import '../theme/app_theme.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  // Choix gardé en mémoire ; null = pas encore demandé
  static bool? notifications;

  @override
  void initState() {
    super.initState();
    if (notifications == null) {
      WidgetsBinding.instance.addPostFrameCallback((_) => askNotifications());
    }
  }

  Future<void> askNotifications() async {
    final answer = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Activer les notifications ?'),
        content: const Text('Soyez informé de vos points et du classement.'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('Non merci')),
          TextButton(
              onPressed: () => Navigator.pop(context, true),
              child: const Text('Activer')),
        ],
      ),
    );
    if (mounted && answer != null) setState(() => notifications = answer);
  }

  Widget info(IconData icon, String label, String value) => Card(
        elevation: 0,
        color: Colors.white,
        child: ListTile(
          leading: Icon(icon, color: violet),
          title: Text(label),
          subtitle: Text(value),
        ),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Profil')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          const CircleAvatar(
            radius: 44,
            backgroundColor: coral,
            child: Icon(Icons.person, size: 48, color: Colors.white),
          ),
          const SizedBox(height: 20),
          // Email et prénom/nom : temporaires, à lire depuis Firestore
          const Card(child: ListTile(title: Text('Prénom'), subtitle: UserText('firstName'))),
          const Card(child: ListTile(title: Text('Nom'), subtitle: UserText('lastName'))),
          const Card(child: ListTile(title: Text('Email'), subtitle: UserText('email'))),
          Card(
            elevation: 0,
            color: Colors.white,
            child: ListTile(
              leading: const Icon(Icons.star_outline, color: violet),
              title: const Text('Points'),
              subtitle: const UserPointsText(),
            ),
          ),
          info(Icons.emoji_events_outlined, 'Classement', '#$userRank'),
          SwitchListTile(
            title: const Text('Notifications'),
            value: notifications ?? false,
            // TODO : permission et NotificationService du Membre 6
            onChanged: (value) => setState(() => notifications = value),
          ),
          const SizedBox(height: 12),
          OutlinedButton.icon(
            onPressed: () => AuthService().logout(),
            icon: const Icon(Icons.logout),
            label: const Text('Se déconnecter'),
          ),
        ],
      ),
    );
  }
}
