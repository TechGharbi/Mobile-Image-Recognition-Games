import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'package:image_picker/image_picker.dart';

final baseUrl = kIsWeb
    ? 'http://${Uri.base.host}:8000/api/v1'
    : 'http://10.0.2.2:8000/api/v1';

Future<Map<String, dynamic>> checkPhoto(
    XFile photo, String gameId, String targetId, int attempt) async {
  const userId = 'user_test'; // à remplacer par l'UID Firebase

  final request = http.MultipartRequest('POST', Uri.parse('$baseUrl/classify'))
    ..fields['game_id'] = gameId
    ..fields['user_id'] = userId
    ..files.add(http.MultipartFile.fromBytes(
      'image',
      await photo.readAsBytes(),
      filename: 'photo.jpg',
      contentType: MediaType.parse(photo.mimeType ?? 'image/jpeg'),
    ));
  final first = await http.Response.fromStream(
      await request.send().timeout(const Duration(seconds: 30)));
  final result = _decode(first)['classification'];

  final second = await http
      .post(Uri.parse('$baseUrl/validate'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'game_id': gameId,
            'user_id': userId,
            'target_id': targetId,
            'predicted_class': result['predicted_class'],
            'confidence': result['confidence'],
            'attempt_number': attempt,
          }))
      .timeout(const Duration(seconds: 10));
  return _decode(second);
}

Map<String, dynamic> _decode(http.Response response) {
  final data = jsonDecode(utf8.decode(response.bodyBytes));
  if (response.statusCode != 200) throw Exception(data['error']['message']);
  return data;
}
