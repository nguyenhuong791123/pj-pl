import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import '../store/auth_store.dart';
import '../api/api_client.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  Map<String, dynamic>? _userDetail;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadProfile();
  }

  Future<void> _loadProfile() async {
    final token = context.read<AuthStore>().token;
    final user = context.read<AuthStore>().user;
    if (user == null) return;
    try {
      final api = ApiClient(token: token);
      final res = await api.get('/users/${user.id}');
      if (res['status'] == 'success') {
        setState(() {
          _userDetail = res['data'] as Map<String, dynamic>?;
          _loading = false;
        });
      } else {
        setState(() { _loading = false; });
      }
    } catch (_) {
      setState(() { _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    final user = context.watch<AuthStore>().user;

    return Scaffold(
      appBar: AppBar(title: const Text('マイページ')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  // アバター
                  CircleAvatar(
                    radius: 48,
                    backgroundColor: const Color(0xFF6366F1),
                    child: Text(
                      user?.name.substring(0, 1) ?? 'U',
                      style: const TextStyle(color: Colors.white, fontSize: 32, fontWeight: FontWeight.bold),
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(user?.name ?? '', style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 4),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                    decoration: BoxDecoration(color: const Color(0xFF6366F1).withOpacity(0.1), borderRadius: BorderRadius.circular(12)),
                    child: Text(user?.role ?? '', style: const TextStyle(color: Color(0xFF6366F1), fontWeight: FontWeight.w600, fontSize: 13)),
                  ),
                  const SizedBox(height: 24),
                  // 情報カード
                  Container(
                    decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(12), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.06), blurRadius: 8)]),
                    child: Column(
                      children: [
                        _infoTile(Icons.email_outlined, 'メールアドレス', user?.email ?? '-'),
                        const Divider(height: 1),
                        _infoTile(Icons.business_outlined, '部署', _userDetail?['department_name'] as String? ?? '-'),
                        const Divider(height: 1),
                        _infoTile(Icons.work_outline, '雇用種別', _employeeTypeLabel(_userDetail?['employee_type'] as String? ?? '-')),
                        if (_userDetail?['contract_end_date'] != null) ...[
                          const Divider(height: 1),
                          _infoTile(Icons.calendar_today_outlined, '契約終了日', _userDetail!['contract_end_date'] as String),
                        ],
                      ],
                    ),
                  ),
                  const SizedBox(height: 24),
                  // ログアウトボタン
                  SizedBox(
                    width: double.infinity,
                    child: OutlinedButton.icon(
                      onPressed: () async {
                        final token = context.read<AuthStore>().token;
                        try {
                          final api = ApiClient(token: token);
                          await api.post('/auth/logout', {});
                        } catch (_) {}
                        if (mounted) {
                          await context.read<AuthStore>().logout();
                          if (mounted) context.go('/login');
                        }
                      },
                      icon: const Icon(Icons.logout, color: Colors.red),
                      label: const Text('ログアウト', style: TextStyle(color: Colors.red)),
                      style: OutlinedButton.styleFrom(
                        side: const BorderSide(color: Colors.red),
                        padding: const EdgeInsets.symmetric(vertical: 14),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                      ),
                    ),
                  ),
                ],
              ),
            ),
    );
  }

  Widget _infoTile(IconData icon, String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      child: Row(
        children: [
          Icon(icon, size: 18, color: Colors.grey),
          const SizedBox(width: 12),
          Text(label, style: const TextStyle(fontSize: 13, color: Colors.grey)),
          const Spacer(),
          Text(value, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
        ],
      ),
    );
  }

  String _employeeTypeLabel(String type) {
    if (type == 'EMPLOYEE') return '社員';
    if (type == 'BP') return 'BP';
    return type;
  }
}
