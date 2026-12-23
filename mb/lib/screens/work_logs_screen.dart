import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../store/auth_store.dart';
import '../api/api_client.dart';

class WorkLogsScreen extends StatefulWidget {
  const WorkLogsScreen({super.key});

  @override
  State<WorkLogsScreen> createState() => _WorkLogsScreenState();
}

class _WorkLogsScreenState extends State<WorkLogsScreen> {
  List<dynamic> _logs = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadLogs();
  }

  Future<void> _loadLogs() async {
    final token = context.read<AuthStore>().token;
    setState(() { _loading = true; _error = null; });
    try {
      final api = ApiClient(token: token);
      final res = await api.get('/work-logs', params: {'per_page': '30'});
      if (res['status'] == 'success') {
        final data = res['data'] as Map<String, dynamic>?;
        setState(() {
          _logs = (data?['items'] as List<dynamic>?) ?? [];
          _loading = false;
        });
      } else {
        setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
      }
    } catch (e) {
      setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
    }
  }

  Future<void> _showCreateDialog() async {
    final token = context.read<AuthStore>().token;
    final user = context.read<AuthStore>().user;

    // プロジェクト一覧取得
    List<dynamic> projects = [];
    try {
      final api = ApiClient(token: token);
      final res = await api.get('/projects', params: {'per_page': '100'});
      if (res['status'] == 'success') {
        final data = res['data'] as Map<String, dynamic>?;
        projects = (data?['items'] as List<dynamic>?) ?? [];
      }
    } catch (_) {}

    if (!mounted) return;

    String? selectedProjectId;
    final dateCtrl = TextEditingController(text: DateTime.now().toIso8601String().substring(0, 10));
    double hours = 8.0;
    final descCtrl = TextEditingController();

    await showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setS) => AlertDialog(
          title: const Text('工数登録'),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('プロジェクト *', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
                const SizedBox(height: 6),
                DropdownButtonFormField<String>(
                  value: selectedProjectId,
                  decoration: InputDecoration(border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)), isDense: true, contentPadding: const EdgeInsets.symmetric(horizontal: 10, vertical: 10)),
                  hint: const Text('選択してください', style: TextStyle(fontSize: 13)),
                  items: projects.map((p) {
                    final proj = p as Map<String, dynamic>;
                    return DropdownMenuItem<String>(value: proj['id'] as String, child: Text(proj['name'] as String? ?? '', style: const TextStyle(fontSize: 13)));
                  }).toList(),
                  onChanged: (v) => setS(() { selectedProjectId = v; }),
                ),
                const SizedBox(height: 12),
                const Text('作業日 *', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
                const SizedBox(height: 6),
                TextField(
                  controller: dateCtrl,
                  decoration: InputDecoration(border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)), isDense: true, contentPadding: const EdgeInsets.symmetric(horizontal: 10, vertical: 10), hintText: 'YYYY-MM-DD'),
                  keyboardType: TextInputType.datetime,
                ),
                const SizedBox(height: 12),
                Text('工数（時間）: ${hours.toStringAsFixed(1)}h', style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
                Slider(
                  value: hours,
                  min: 0.5,
                  max: 24,
                  divisions: 47,
                  label: '${hours.toStringAsFixed(1)}h',
                  onChanged: (v) => setS(() { hours = v; }),
                  activeColor: const Color(0xFF6366F1),
                ),
                const SizedBox(height: 12),
                const Text('作業内容', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
                const SizedBox(height: 6),
                TextField(
                  controller: descCtrl,
                  maxLines: 3,
                  decoration: InputDecoration(border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)), isDense: true, contentPadding: const EdgeInsets.all(10)),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('キャンセル')),
            ElevatedButton(
              onPressed: () async {
                if (selectedProjectId == null || user == null) return;
                try {
                  final api = ApiClient(token: token);
                  final key = 'wl-${DateTime.now().millisecondsSinceEpoch}';
                  final res = await api.post('/work-logs', {
                    'user_id': user.id,
                    'project_id': selectedProjectId,
                    'work_date': dateCtrl.text,
                    'hours': hours,
                    'description': descCtrl.text.isEmpty ? null : descCtrl.text,
                    'idempotency_key': key,
                  });
                  if (res['status'] == 'success') {
                    if (mounted) Navigator.pop(ctx);
                    _loadLogs();
                    if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('工数を登録しました')));
                  } else {
                    final msg = (res['error'] as Map?)?['message'] as String? ?? '登録に失敗しました';
                    if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg), backgroundColor: Colors.red));
                  }
                } catch (e) {
                  if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('登録に失敗しました'), backgroundColor: Colors.red));
                }
              },
              style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF6366F1), foregroundColor: Colors.white),
              child: const Text('登録'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('工数登録'),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: _loadLogs),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
              : RefreshIndicator(
                  onRefresh: _loadLogs,
                  child: _logs.isEmpty
                      ? const Center(child: Text('工数がありません', style: TextStyle(color: Colors.grey)))
                      : ListView.builder(
                          padding: const EdgeInsets.all(12),
                          itemCount: _logs.length,
                          itemBuilder: (ctx, i) {
                            final wl = _logs[i] as Map<String, dynamic>;
                            return Card(
                              margin: const EdgeInsets.only(bottom: 8),
                              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                              child: ListTile(
                                leading: Container(
                                  width: 44,
                                  height: 44,
                                  decoration: BoxDecoration(color: const Color(0xFF6366F1).withOpacity(0.1), borderRadius: BorderRadius.circular(8)),
                                  child: Center(
                                    child: Text('${(wl['hours'] as num?)?.toStringAsFixed(0) ?? 0}h', style: const TextStyle(color: Color(0xFF6366F1), fontWeight: FontWeight.bold, fontSize: 13)),
                                  ),
                                ),
                                title: Text(wl['project_name'] as String? ?? '-', style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
                                subtitle: Text('${wl['work_date']} | ${wl['user_name']}', style: const TextStyle(fontSize: 12)),
                                trailing: wl['description'] != null
                                    ? const Icon(Icons.notes, size: 16, color: Colors.grey)
                                    : null,
                              ),
                            );
                          },
                        ),
                ),
      floatingActionButton: FloatingActionButton(
        onPressed: _showCreateDialog,
        backgroundColor: const Color(0xFF6366F1),
        child: const Icon(Icons.add, color: Colors.white),
      ),
    );
  }
}
