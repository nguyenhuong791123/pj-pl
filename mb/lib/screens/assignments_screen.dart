import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../store/auth_store.dart';
import '../api/api_client.dart';

class AssignmentsScreen extends StatefulWidget {
  const AssignmentsScreen({super.key});

  @override
  State<AssignmentsScreen> createState() => _AssignmentsScreenState();
}

class _AssignmentsScreenState extends State<AssignmentsScreen> {
  List<dynamic> _assignments = [];
  bool _loading = true;
  String? _error;
  String _statusFilter = '';

  final _statusLabels = {
    '': 'すべて',
    'DRAFT': '下書き',
    'PENDING': '承認待ち',
    'APPROVED': '承認済',
    'REJECTED': '却下',
    'COMPLETED': '完了',
    'CANCELLED': 'キャンセル',
  };

  @override
  void initState() {
    super.initState();
    _loadAssignments();
  }

  Future<void> _loadAssignments() async {
    final token = context.read<AuthStore>().token;
    setState(() { _loading = true; _error = null; });
    try {
      final api = ApiClient(token: token);
      final params = <String, String>{'per_page': '50'};
      if (_statusFilter.isNotEmpty) params['status'] = _statusFilter;
      final res = await api.get('/assignments', params: params);
      if (res['status'] == 'success') {
        final data = res['data'] as Map<String, dynamic>?;
        setState(() {
          _assignments = (data?['items'] as List<dynamic>?) ?? [];
          _loading = false;
        });
      } else {
        setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
      }
    } catch (e) {
      setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
    }
  }

  Future<void> _updateStatus(String id, String status, int stateVersion) async {
    final token = context.read<AuthStore>().token;
    try {
      final api = ApiClient(token: token);
      final res = await api.post('/assignments/$id/status', {'status': status, 'state_version': stateVersion});
      if (res['status'] == 'success') {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('ステータスを更新しました')));
        }
        _loadAssignments();
      } else {
        final msg = (res['error'] as Map?)?['message'] as String? ?? '更新に失敗しました';
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg), backgroundColor: Colors.red));
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('更新に失敗しました'), backgroundColor: Colors.red));
    }
  }

  Color _statusColor(String status) {
    switch (status) {
      case 'APPROVED': return const Color(0xFF10B981);
      case 'PENDING': return const Color(0xFFF59E0B);
      case 'REJECTED': return const Color(0xFFEF4444);
      case 'COMPLETED': return const Color(0xFF6366F1);
      case 'CANCELLED': return Colors.grey;
      default: return const Color(0xFF64748B);
    }
  }

  String _statusLabel(String status) => _statusLabels[status] ?? status;

  @override
  Widget build(BuildContext context) {
    final user = context.watch<AuthStore>().user;

    return Scaffold(
      appBar: AppBar(
        title: const Text('アサイン一覧'),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: _loadAssignments),
        ],
      ),
      body: Column(
        children: [
          // フィルター
          SizedBox(
            height: 44,
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              children: _statusLabels.entries.map((e) {
                final selected = _statusFilter == e.key;
                return Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: FilterChip(
                    label: Text(e.value, style: TextStyle(fontSize: 12, color: selected ? Colors.white : Colors.black87)),
                    selected: selected,
                    onSelected: (_) {
                      setState(() { _statusFilter = e.key; });
                      _loadAssignments();
                    },
                    selectedColor: const Color(0xFF6366F1),
                    backgroundColor: Colors.grey[100],
                  ),
                );
              }).toList(),
            ),
          ),
          // リスト
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _error != null
                    ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
                    : _assignments.isEmpty
                        ? const Center(child: Text('アサインがありません', style: TextStyle(color: Colors.grey)))
                        : RefreshIndicator(
                            onRefresh: _loadAssignments,
                            child: ListView.builder(
                              padding: const EdgeInsets.all(12),
                              itemCount: _assignments.length,
                              itemBuilder: (ctx, i) {
                                final a = _assignments[i] as Map<String, dynamic>;
                                final status = a['status'] as String? ?? '';
                                final stateVersion = (a['state_version'] as num?)?.toInt() ?? 1;
                                final canApprove = status == 'PENDING' && user?.role == 'ADMIN';
                                final canReject = status == 'PENDING' && (user?.role == 'ADMIN' || user?.role == 'PM');
                                return Card(
                                  margin: const EdgeInsets.only(bottom: 8),
                                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                                  child: Padding(
                                    padding: const EdgeInsets.all(14),
                                    child: Column(
                                      crossAxisAlignment: CrossAxisAlignment.start,
                                      children: [
                                        Row(
                                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                          children: [
                                            Expanded(
                                              child: Text(a['user_name'] as String? ?? '-', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15)),
                                            ),
                                            Container(
                                              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                                              decoration: BoxDecoration(
                                                color: _statusColor(status).withOpacity(0.1),
                                                borderRadius: BorderRadius.circular(12),
                                              ),
                                              child: Text(_statusLabel(status), style: TextStyle(color: _statusColor(status), fontSize: 11, fontWeight: FontWeight.w600)),
                                            ),
                                          ],
                                        ),
                                        const SizedBox(height: 6),
                                        Text(a['project_name'] as String? ?? '-', style: const TextStyle(color: Color(0xFF6366F1), fontSize: 13)),
                                        const SizedBox(height: 4),
                                        Text(
                                          '${a['start_date']} 〜 ${a['end_date']}  |  ${a['allocation_pct']}%',
                                          style: const TextStyle(fontSize: 12, color: Colors.grey),
                                        ),
                                        if (canApprove || canReject) ...[
                                          const SizedBox(height: 10),
                                          Row(
                                            children: [
                                              if (canApprove)
                                                Expanded(
                                                  child: ElevatedButton(
                                                    onPressed: () => _updateStatus(a['id'] as String, 'APPROVED', stateVersion),
                                                    style: ElevatedButton.styleFrom(
                                                      backgroundColor: const Color(0xFF10B981),
                                                      foregroundColor: Colors.white,
                                                      padding: const EdgeInsets.symmetric(vertical: 8),
                                                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                                                    ),
                                                    child: const Text('承認', style: TextStyle(fontSize: 13)),
                                                  ),
                                                ),
                                              if (canApprove) const SizedBox(width: 8),
                                              if (canReject)
                                                Expanded(
                                                  child: OutlinedButton(
                                                    onPressed: () => _updateStatus(a['id'] as String, 'REJECTED', stateVersion),
                                                    style: OutlinedButton.styleFrom(
                                                      foregroundColor: const Color(0xFFEF4444),
                                                      side: const BorderSide(color: Color(0xFFEF4444)),
                                                      padding: const EdgeInsets.symmetric(vertical: 8),
                                                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                                                    ),
                                                    child: const Text('却下', style: TextStyle(fontSize: 13)),
                                                  ),
                                                ),
                                            ],
                                          ),
                                        ],
                                      ],
                                    ),
                                  ),
                                );
                              },
                            ),
                          ),
          ),
        ],
      ),
    );
  }
}
