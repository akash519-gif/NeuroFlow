import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../models/brain_analysis.dart';

class NeuroflowApi {
  NeuroflowApi._();

  static Uri _u(String path) => Uri.parse('${ApiConfig.baseUrl}$path');

  static Future<Map<String, dynamic>> health() async {
    final res = await http.get(_u('/'));
    if (res.statusCode != 200) {
      throw Exception('health failed: ${res.statusCode} ${res.body}');
    }
    if (res.body.isEmpty) return {};
    final decoded = jsonDecode(res.body);
    if (decoded is Map<String, dynamic>) return decoded;
    return {'body': decoded};
  }

  static Future<void> ensureUser(String userId, {int age = 30}) async {
    final res = await http.post(
      _u('/users/create'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'user_id': userId,
        'age': age,
        'preferences': {'client': 'flutter'},
      }),
    );
    if (res.statusCode != 201 && res.statusCode != 200 && res.statusCode != 409) {
      throw Exception('create user failed: ${res.statusCode} ${res.body}');
    }
  }

  static Future<String> startSession(String userId, {String mode = 'calm'}) async {
    final res = await http.post(
      _u('/sessions/start'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'user_id': userId, 'meditation_mode': mode}),
    );
    if (res.statusCode != 200) {
      throw Exception('start session failed: ${res.statusCode} ${res.body}');
    }
    final m = jsonDecode(res.body) as Map<String, dynamic>;
    return m['session_id'] as String;
  }

  static Future<BrainAnalysis> analyzeEeg(String sessionId, List<double> eegMv) async {
    final res = await http.post(
      _u('/eeg/analyze'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'session_id': sessionId,
        'eeg_raw_mV': eegMv,
        'timestamp': DateTime.now().toIso8601String(),
      }),
    );
    if (res.statusCode != 200) {
      throw Exception('analyze failed: ${res.statusCode} ${res.body}');
    }
    return BrainAnalysis.fromJson(jsonDecode(res.body) as Map<String, dynamic>);
  }

  static Future<Map<String, dynamic>> endSession(String sessionId) async {
    final res = await http.post(_u('/sessions/$sessionId/end'));
    if (res.statusCode != 200) {
      throw Exception('end session failed: ${res.statusCode} ${res.body}');
    }
    return jsonDecode(res.body) as Map<String, dynamic>;
  }

  static Future<Map<String, dynamic>> getReport(String sessionId) async {
    final res = await http.get(_u('/sessions/$sessionId/report'));
    if (res.statusCode != 200) {
      throw Exception('report failed: ${res.statusCode} ${res.body}');
    }
    return jsonDecode(res.body) as Map<String, dynamic>;
  }
}
