import 'dart:convert';

import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'package:image_picker/image_picker.dart';

final baseUrl = kIsWeb
    ? 'http://${Uri.base.host}:8000/api/v1'
    : 'http://10.0.2.2:8000/api/v1';

Future<List<Map<String, dynamic>>> fetchGameTargets(
  String gameId,
) async {
  final response = await http
      .get(Uri.parse('$baseUrl/games/$gameId'))
      .timeout(const Duration(seconds: 10));

  final data = _decode(response);
  final game = data['game'];

  if (game is! Map<String, dynamic>) {
    throw Exception('Réponse du jeu invalide.');
  }

  final targets = game['targets'];

  if (targets is! List || targets.isEmpty) {
    throw Exception('Aucune cible disponible pour ce jeu.');
  }

  return targets
      .map((target) => Map<String, dynamic>.from(target as Map))
      .toList();
}

Future<Map<String, dynamic>> checkPhoto(
  XFile photo,
  String gameId,
  String targetId,
  int attempt,
  String gameSessionId,
) async {
  // Recuperer l'utilisateur Firebase Auth connecte.
  final user = FirebaseAuth.instance.currentUser;

  if (user == null) {
    throw Exception('Aucun utilisateur connecte. Connectez-vous pour jouer.');
  }

  final userId = user.uid;

  // Etape 1 : classification IA.
  final request = http.MultipartRequest('POST', Uri.parse('$baseUrl/classify'))
    ..fields['game_id'] = gameId
    ..fields['user_id'] = userId
    ..files.add(
      http.MultipartFile.fromBytes(
        'image',
        await photo.readAsBytes(),
        filename: 'photo.jpg',
        contentType: MediaType.parse(photo.mimeType ?? 'image/jpeg'),
      ),
    );

  final first = await http.Response.fromStream(
    await request.send().timeout(const Duration(seconds: 30)),
  );

  final classification = _decode(first)['classification'];

  // Etape 2 : validation de la reponse.
  final second = await http
      .post(
        Uri.parse('$baseUrl/validate'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'game_id': gameId,
          'user_id': userId,
          'target_id': targetId,
          'predicted_class': classification['predicted_class'],
          'confidence': classification['confidence'],
          'attempt_number': attempt,
        }),
      )
      .timeout(const Duration(seconds: 10));

  final validation = _decode(second);

  // Une partie est terminee si la cible est trouvee
  // ou si aucune tentative ne reste.
  final isFinished =
      validation['is_correct'] == true || validation['attempts_remaining'] == 0;

  // Etape 3 : enregistrer le resultat final dans Firebase.
  if (isFinished) {
    final resultResponse = await http
        .post(
          Uri.parse('$baseUrl/results'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'game_session_id': gameSessionId,
            'game_id': gameId,
            'user_id': userId,
            'target_id': targetId,
            'attempts': attempt,
            'is_success': validation['is_correct'] == true,
          }),
        )
        .timeout(const Duration(seconds: 10));

    final savedResult = _decode(resultResponse);

    // On conserve la reponse de validation utilisee par l'interface.
    return {...validation, 'saved_result': savedResult};
  }

  // Partie non terminee : aucune sauvegarde finale.
  return validation;
}

Map<String, dynamic> _decode(http.Response response) {
  final data = jsonDecode(utf8.decode(response.bodyBytes));

  if (response.statusCode < 200 || response.statusCode >= 300) {
    String message = 'Erreur HTTP ${response.statusCode}';

    if (data is Map<String, dynamic>) {
      final error = data['error'];

      if (error is Map<String, dynamic>) {
        message = error['message']?.toString() ?? message;
      } else if (data['detail'] != null) {
        message = data['detail'].toString();
      }
    }

    throw Exception(message);
  }

  if (data is! Map<String, dynamic>) {
    throw Exception('Reponse serveur invalide.');
  }

  return data;
}
