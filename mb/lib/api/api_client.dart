import 'dart:convert';
import 'package:http/http.dart' as http;

const String _apiBase = String.fromEnvironment('API_BASE', defaultValue: '/api');

class ApiClient {
  final String? token;
  ApiClient({this.token});

  /// 認証付きの呼び出しが 401 (トークンの期限切れ・無効化・BE の再作成で検証できない等) の時に呼ぶ。
  /// main.dart でログアウトを登録し、ログイン画面に戻す (Web 版の 401 でログアウトするのと同じ動き)
  static void Function()? onUnauthorized;

  Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    if (token != null) 'Authorization': 'Bearer $token',
  };

  Future<Map<String, dynamic>> get(String path, {Map<String, String>? params}) async {
    final uri = _buildUri(path, params);
    final res = await http.get(uri, headers: _headers).timeout(const Duration(seconds: 10));
    return _parse(res);
  }

  Future<Map<String, dynamic>> post(String path, Map<String, dynamic> body) async {
    final uri = _buildUri(path, null);
    final res = await http.post(uri, headers: _headers, body: jsonEncode(body)).timeout(const Duration(seconds: 10));
    return _parse(res);
  }

  Uri _buildUri(String path, Map<String, String>? params) {
    final base = _apiBase.endsWith('/') ? _apiBase.substring(0, _apiBase.length - 1) : _apiBase;
    final fullPath = '$base$path';
    if (params != null && params.isNotEmpty) {
      return Uri.parse(fullPath).replace(queryParameters: params);
    }
    return Uri.parse(fullPath);
  }

  Map<String, dynamic> _parse(http.Response res) {
    final body = jsonDecode(res.body) as Map<String, dynamic>;
    if (res.statusCode == 401 && token != null) {
      onUnauthorized?.call();
    }
    if (res.statusCode >= 400) {
      throw ApiException(
        statusCode: res.statusCode,
        message: (body['error'] as Map<String, dynamic>?)?['message'] as String? ?? '不明なエラー',
      );
    }
    return body;
  }
}

class ApiException implements Exception {
  final int statusCode;
  final String message;
  ApiException({required this.statusCode, required this.message});
  @override
  String toString() => 'ApiException($statusCode): $message';
}