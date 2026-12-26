import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../data/mock_data.dart';
import '../theme/app_theme.dart';

class ChallengeScreen extends StatefulWidget {
  const ChallengeScreen(this.index, {super.key});
  final int index;

  @override
  State<ChallengeScreen> createState() => _ChallengeScreenState();
}

class _ChallengeScreenState extends State<ChallengeScreen> {
  Uint8List? photo;

  Future<void> takePhoto() async {
    final file = await ImagePicker()
        .pickImage(source: ImageSource.camera, maxWidth: 1024);
    if (file == null) return;
    final bytes = await file.readAsBytes();
    if (mounted) setState(() => photo = bytes);
  }

  // TODO : envoyer la photo au backend et afficher sa réponse (succès, points, son)
  void send() => ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
      content: Text('Démo : le backend n’est pas encore connecté')));

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(games[widget.index])),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            Text('Trouvez : ${targets[widget.index]}',
                style: const TextStyle(
                    fontSize: 24, fontWeight: FontWeight.bold)),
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
            FilledButton.icon(
              onPressed: takePhoto,
              icon: const Icon(Icons.photo_camera),
              label: Text(photo == null ? 'Prendre une photo' : 'Reprendre'),
            ),
            if (photo != null)
              TextButton(onPressed: send, child: const Text('Envoyer')),
          ],
        ),
      ),
    );
  }
}
