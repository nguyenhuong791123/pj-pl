import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../store/auth_store.dart';
import '../api/api_client.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  Map<String, dynamic>? _dashboardData;
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadDashboard();
  }

  Future<void> _loadDashboard() async {
    final token = context.read<AuthStore>().token;
    try {
      final api = ApiClient(token: token);
      final res = await api.get('/dashboard');
      if (res['status'] == 'success') {
        setState(() {
          _dashboardData = res['data'] as Map<String, dynamic>?;
          _loading = false;
        });
      } else {
        setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
      }
    } catch (e) {
      setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    final user = context.watch<AuthStore>().user;

    return Scaffold(
      appBar: AppBar(
        title: const Text('ホーム'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () { setState(() { _loading = true; }); _loadDashboard(); },
          ),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.error_outline, size: 48, color: Colors.red),
                    const SizedBox(height: 16),
                    Text(_error!, style: const TextStyle(color: Colors.red)),
                    const SizedBox(height: 16),
                    ElevatedButton(onPressed: () { setState(() { _loading = true; _error = null; }); _loadDashboard(); }, child: const Text('再試行')),
                  ],
                ))
              : RefreshIndicator(
                  onRefresh: _loadDashboard,
                  child: SingleChildScrollView(
                    physics: const AlwaysScrollableScrollPhysics(),
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        // ようこそメッセージ
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            gradient: const LinearGradient(
                              colors: [Color(0xFF6366F1), Color(0xFF4F46E5)],
                            ),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Row(
                            children: [
                              CircleAvatar(
                                backgroundColor: Colors.white.withOpacity(0.3),
                                child: Text(
                                  user?.name.substring(0, 1) ?? 'U',
                                  style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
                                ),
                              ),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text('こんにちは、${user?.name ?? ''}さん', style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 16)),
                                    Text(user?.role ?? '', style: TextStyle(color: Colors.white.withOpacity(0.8), fontSize: 12)),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 20),
                        // KPI カード
                        const Text('KPI サマリー', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                        const SizedBox(height: 12),
                        if (_dashboardData != null) ...[
                          _buildKpiGrid(_dashboardData!['kpi'] as Map<String, dynamic>? ?? {}),
                          const SizedBox(height: 20),
                          const Text('アラート', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 12),
                          _buildAlerts((_dashboardData!['alerts'] as List<dynamic>?) ?? []),
                        ],
                      ],
                    ),
                  ),
                ),
    );
  }

  Widget _buildKpiGrid(Map<String, dynamic> kpi) {
    final items = [
      {'label': '登録メンバー', 'value': '${kpi['total_members'] ?? 0}', 'icon': Icons.people, 'color': const Color(0xFF6366F1)},
      {'label': '進行中PJ', 'value': '${kpi['active_projects'] ?? 0}', 'icon': Icons.folder, 'color': const Color(0xFF3B82F6)},
      {'label': '承認待ち', 'value': '${kpi['pending_assignments'] ?? 0}', 'icon': Icons.pending_actions, 'color': const Color(0xFFF59E0B)},
      {'label': '過稼働', 'value': '${kpi['overloaded_members'] ?? 0}', 'icon': Icons.warning_amber, 'color': const Color(0xFFEF4444)},
    ];

    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        crossAxisSpacing: 12,
        mainAxisSpacing: 12,
        childAspectRatio: 1.5,
      ),
      itemCount: items.length,
      itemBuilder: (ctx, i) {
        final item = items[i];
        return Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(12),
            boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.06), blurRadius: 8)],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Icon(item['icon'] as IconData, color: item['color'] as Color, size: 24),
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(item['value'] as String, style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold, color: item['color'] as Color)),
                  Text(item['label'] as String, style: const TextStyle(fontSize: 11, color: Colors.grey)),
                ],
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildAlerts(List<dynamic> alerts) {
    if (alerts.isEmpty) {
      return Container(
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(12)),
        child: const Center(child: Text('アラートはありません', style: TextStyle(color: Colors.grey))),
      );
    }

    return Column(
      children: alerts.take(5).map((a) {
        final alert = a as Map<String, dynamic>;
        final severity = alert['severity'] as String? ?? 'LOW';
        Color alertColor;
        IconData alertIcon;
        switch (severity) {
          case 'HIGH':
            alertColor = const Color(0xFFEF4444);
            alertIcon = Icons.error_outline;
            break;
          case 'MEDIUM':
            alertColor = const Color(0xFFF59E0B);
            alertIcon = Icons.warning_amber_outlined;
            break;
          default:
            alertColor = const Color(0xFF6366F1);
            alertIcon = Icons.info_outline;
        }
        return Container(
          margin: const EdgeInsets.only(bottom: 8),
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: alertColor.withOpacity(0.08),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: alertColor.withOpacity(0.3)),
          ),
          child: Row(
            children: [
              Icon(alertIcon, color: alertColor, size: 18),
              const SizedBox(width: 10),
              Expanded(child: Text(alert['message'] as String? ?? '', style: const TextStyle(fontSize: 13))),
            ],
          ),
        );
      }).toList(),
    );
  }
}
