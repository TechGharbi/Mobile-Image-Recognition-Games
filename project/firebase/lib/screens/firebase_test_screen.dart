import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../services/notification_service.dart';
import '../services/score_service.dart';
import '../widgets/player_summary_card.dart';
import 'history_screen.dart';
import 'leaderboard_screen.dart';

/// Écran de TEST du module Firebase (à supprimer / ignorer à l'intégration).
/// Permet de tester profil, historique, classement et notifications
/// sans dépendre du travail des autres membres.
///
/// Les scores ne s'écrivent PAS depuis Flutter : c'est le Backend M4 qui les
/// enregistre. Pour simuler une partie, ajoutez un document dans la console
/// Firestore : users/{uid}/games avec points (nombre) et game_name (texte).
class FirebaseTestScreen extends StatefulWidget {
  const FirebaseTestScreen({super.key});

  @override
  State<FirebaseTestScreen> createState() => _FirebaseTestScreenState();
}

class _FirebaseTestScreenState extends State<FirebaseTestScreen> {
  final _auth = FirebaseAuth.instance;
  bool _busy = false;
  String _log = '';

  void _addLog(String msg) {
    if (!mounted) return;
    setState(() => _log = '${TimeOfDay.now().format(context)}  $msg\n$_log');
  }

  Future<void> _run(String label, Future<void> Function() action) async {
    setState(() => _busy = true);
    try {
      await action();
      _addLog('✅ $label');
    } catch (e) {
      _addLog('❌ $label : $e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _signInAnonymously() => _run('Connexion anonyme', () async {
        await _auth.signInAnonymously();
        final uid = _auth.currentUser!.uid;
        await ScoreService.instance.ensureUserDocument(
          firstName: 'Test',
          lastName: 'Joueur-${uid.substring(0, 4)}',
        );
        await NotificationService.instance.saveTokenForCurrentUser();
      });

  Future<void> _registerToken() => _run('Token FCM enregistré', () async {
        await ScoreService.instance.ensureUserDocument();
        await NotificationService.instance.saveTokenForCurrentUser();
      });

  Future<void> _copyUid() => _run('UID copié', () async {
        final uid = _auth.currentUser?.uid;
        if (uid == null) throw 'Aucun utilisateur connecté';
        await Clipboard.setData(ClipboardData(text: uid));
      });

  Future<void> _copyToken() => _run('Token FCM copié', () async {
        final token = await NotificationService.instance.getToken();
        if (token == null) throw 'Token indisponible';
        await Clipboard.setData(ClipboardData(text: token));
        debugPrint('FCM TOKEN: $token');
      });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Test Firebase – Membre 6')),
      body: StreamBuilder<User?>(
        stream: _auth.authStateChanges(),
        builder: (context, snap) {
          final user = snap.data;
          final enabled = user != null && !_busy;

          return ListView(
            padding: const EdgeInsets.all(12),
            children: [
              if (user == null) ...[
                const Text('Aucun utilisateur connecté.'),
                const SizedBox(height: 8),
                FilledButton(
                  onPressed: _busy ? null : _signInAnonymously,
                  child: const Text('Connexion anonyme (test)'),
                ),
              ] else ...[
                Text('UID : ${user.uid}', style: const TextStyle(fontSize: 12)),
                const PlayerSummaryCard(),
              ],
              const Divider(),
              const Text('1. Scores (écrits par le Backend)',
                  style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 4),
              const Text(
                'Pour simuler une partie : console Firestore, users/{uid}/games, '
                'nouveau document avec points (nombre) et game_name (texte). '
                'Copiez votre UID avec le bouton ci-dessous.',
                style: TextStyle(fontSize: 12),
              ),
              Wrap(
                spacing: 8,
                children: [
                  OutlinedButton(
                    onPressed: enabled ? _copyUid : null,
                    child: const Text('Copier mon UID'),
                  ),
                  OutlinedButton(
                    onPressed: enabled ? _registerToken : null,
                    child: const Text('Enregistrer profil + token'),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              const Text('2. Historique et classement',
                  style: TextStyle(fontWeight: FontWeight.bold)),
              Wrap(
                spacing: 8,
                children: [
                  OutlinedButton.icon(
                    onPressed: user == null
                        ? null
                        : () => Navigator.push(
                              context,
                              MaterialPageRoute(
                                  builder: (_) => const HistoryScreen()),
                            ),
                    icon: const Icon(Icons.history),
                    label: const Text('Historique'),
                  ),
                  OutlinedButton.icon(
                    onPressed: user == null
                        ? null
                        : () => Navigator.push(
                              context,
                              MaterialPageRoute(
                                  builder: (_) => const LeaderboardScreen()),
                            ),
                    icon: const Icon(Icons.leaderboard),
                    label: const Text('Classement'),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              const Text('3. Notifications',
                  style: TextStyle(fontWeight: FontWeight.bold)),
              Wrap(
                spacing: 8,
                children: [
                  OutlinedButton(
                    onPressed: () => NotificationService.instance.showLocal(
                      title: 'Test local',
                      body: 'Si tu vois ceci, les notifications locales marchent.',
                    ),
                    child: const Text('Notif locale'),
                  ),
                  OutlinedButton(
                    onPressed: () =>
                        NotificationService.instance.notifyGameFailed('Plantes'),
                    child: const Text('Notif partie ratée'),
                  ),
                  OutlinedButton(
                    onPressed: _busy ? null : _copyToken,
                    child: const Text('Copier token FCM'),
                  ),
                ],
              ),
              const Divider(),
              const Text('Journal', style: TextStyle(fontWeight: FontWeight.bold)),
              Text(_log.isEmpty ? '—' : _log, style: const TextStyle(fontSize: 12)),
              if (user != null)
                TextButton(
                  onPressed: () => _auth.signOut(),
                  child: const Text('Se déconnecter'),
                ),
            ],
          );
        },
      ),
    );
  }
}
