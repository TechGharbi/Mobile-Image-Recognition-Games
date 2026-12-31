import 'dart:typed_data';
import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../data/mock_data.dart';
import '../services/game_service.dart';
import '../services/notification_service.dart';
import '../theme/app_theme.dart';
import 'package:flutter/foundation.dart';
import 'package:permission_handler/permission_handler.dart';
import 'dart:async';
import 'package:http/http.dart' as http;
import 'dart:math';

class ChallengeScreen extends StatefulWidget {
  const ChallengeScreen(this.index, {super.key});
  final int index;

  @override
  State<ChallengeScreen> createState() => _ChallengeScreenState();
}

class _ChallengeScreenState extends State<ChallengeScreen> {
  Uint8List? photo;
  XFile? picked;
  int attempt = 1;
  bool loading = false;
  bool finished = false;
  final player = AudioPlayer();
  late final String gameSessionId;
  Map<String, dynamic>? selectedTarget;
  bool targetLoading = true;
  String? targetError;

  static const gameIds = [
    'plants',
    'objects',
    'traffic_signs',
  ];

  IconData get currentGameIcon {
    switch (widget.index) {
      case 0:
        return Icons.local_florist;
      case 1:
        return Icons.chair;
      case 2:
        return Icons.traffic;
      default:
        return Icons.games;
    }
  }
  String get gameId => gameIds[widget.index];

  @override
  void initState() {
    super.initState();

    gameSessionId = 'game_${DateTime.now().microsecondsSinceEpoch}';

    _loadTarget();
  }

  Future<void> _loadTarget() async {
    try {
      final availableTargets = await fetchGameTargets(gameId);

      final random = Random();
      final chosenTarget =
          availableTargets[random.nextInt(availableTargets.length)];

      if (!mounted) return;

      setState(() {
        selectedTarget = chosenTarget;
        targetLoading = false;
        targetError = null;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        targetLoading = false;
        targetError = e.toString();
      });
    }
  }

  @override
  void dispose() {
    player.dispose();
    super.dispose();
  }

  Future<void> takePhoto() async {
      if (!kIsWeb) {
        final status = await Permission.camera.request();
        if (!mounted) return;
        if (!status.isGranted) {
           ScaffoldMessenger.of(context).showSnackBar(SnackBar(
              content: const Text('Autorisez la caméra pour jouer'),
              action: status.isPermanentlyDenied
                 ? const SnackBarAction(
                  label: 'Réglages', onPressed: openAppSettings)
              : null,
            ));
            return;
        }
      }
    final file = await ImagePicker().pickImage(
        source: ImageSource.camera, maxWidth: 1024, imageQuality: 85);
    if (file == null) return;
    final bytes = await file.readAsBytes();
    if (mounted) {
      setState(() {
        picked = file;
        photo = bytes;
      });
    }
  }

  Future<void> send() async {
    if (picked == null || loading || finished) return;
    setState(() => loading = true);
    String message;
    try {
      if (selectedTarget == null) {
        throw Exception('Aucune cible sélectionnée.');
      }

      final r = await checkPhoto(
        picked!,
        gameId,
        selectedTarget!['id'].toString(),
        attempt,
        gameSessionId,
      );
      if (!mounted) return;
      player.play(AssetSource(
          r['is_correct'] ? 'sounds/success.wav' : 'sounds/error.wav'));
      if (r['is_correct']) {
        finished = true;
        message = 'Bravo ! +${r['points_awarded']} points';
      } else {
        finished = r['attempts_remaining'] == 0;
        message = finished
            ? 'Perdu, plus de tentatives'
            : 'Raté, il reste ${r['attempts_remaining']} tentative(s)';
        attempt++;
      }
      if (finished) {
        unawaited(NotificationService.showGameResult(
          won: r['is_correct'] == true,
          gameName: games[widget.index],
          points: (r['points_awarded'] as num?)?.toInt() ?? 0,
        ));
      }
      picked = null; // une nouvelle photo est nécessaire
    } on TimeoutException {
      message = 'Le serveur met trop de temps à répondre. Réessayez.';
    } on http.ClientException {
      message = 'Serveur injoignable. Vérifiez votre connexion et réessayez.';
    } catch (e, stackTrace) {
      debugPrint('========== GAME ERROR ==========');
      debugPrint('Error: $e');
      debugPrint('StackTrace: $stackTrace');
      debugPrint('================================');

      message = 'Une erreur est survenue. Réessayez.';
    }
    if (!mounted) return;
    setState(() => loading = false);
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(games[widget.index])),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            if (targetLoading)
              const CircularProgressIndicator(),

            if (targetError != null)
              Column(
                children: [
                  Text(
                    targetError!,
                    style: const TextStyle(color: Colors.red),
                  ),
                  TextButton(
                    onPressed: () {
                      setState(() {
                        targetLoading = true;
                        targetError = null;
                      });
                      _loadTarget();
                    },
                    child: const Text('Réessayer'),
                  ),
                ],
              ),

            if (selectedTarget != null) ...[
              Text(
                'Trouvez : ${selectedTarget!['display_name']}',
                style: const TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),

              const SizedBox(height: 12),

              if (selectedTarget!['image_url'] != null &&
                  selectedTarget!['image_url'].toString().isNotEmpty)
                Image.network(
                  selectedTarget!['image_url'].toString(),
                  height: 140,
                  fit: BoxFit.contain,
                  errorBuilder: (_, __, ___) =>
                    Icon(currentGameIcon, size: 80),
                )
              else
                Icon(
                  currentGameIcon,
                  size: 80,
                  color: Colors.green,
                ),
            ],
            const SizedBox(height: 20),
            Expanded(
              child: ClipRRect(
                borderRadius: BorderRadius.circular(32),
                child: photo == null
                    ? Container(
                        width: double.infinity,
                        decoration: const BoxDecoration(gradient: gradient),
                        child: const Icon(Icons.center_focus_strong,
                            size: 100, color: Colors.white),
                      )
                    : Image.memory(photo!,
                        width: double.infinity, fit: BoxFit.cover),
              ),
            ),
            const SizedBox(height: 20),
            if (loading) const CircularProgressIndicator(),
            if (!finished)
              FilledButton.icon(
              onPressed: loading || targetLoading || selectedTarget == null
                ? null
                : takePhoto,
              icon: const Icon(Icons.photo_camera),
              label: Text(photo == null ? 'Prendre une photo' : 'Reprendre'),
            ),
            if (picked != null && !finished)
              TextButton(
                  onPressed: loading ? null : send,
                  child: const Text('Envoyer')),
          ],
        ),
      ),
    );
  }
}