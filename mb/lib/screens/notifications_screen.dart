import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../store/auth_store.dart';
import '../api/api_client.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  List<dynamic> _notifications = [];
  int _unreadCount = 0;
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadNotifications();
  }

  Future<void> _loadNotifications() async {
    final token = context.read<AuthStore>().token;
    setState(() { _loading = true; _error = null; });
    try {
      final api = ApiClient(token: token);
      final res = await api.get('/notifications', params: {'per_page': '50'});
      if (res['status'] == 'success') {
        final data = res['data'] as Map<String, dynamic>?;
        setState(() {
          _notifications = (data?['items'] as List<dynamic>?) ?? [];
          _unreadCount = (data?['unread_count'] as num?)?.toInt() ?? 0;
          _loading = false;
        });
      } else {
        setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
      }
    } catch (e) {
      setState(() { _error = 'データの取得に失敗しました'; _loading = false; });
    }
  }

  Future<void> _markAllRead() async {
    final token = context.read<AuthStore>().token;
    try {
      final api = ApiClient(token: token);
      await api.post('/notifications/read-all', {});
      _loadNotifications();
    } catch (_) {}
  }

  Future<void> _markRead(String id) async {
    final token = context.read<AuthStore>().token;
    try {
      final api = ApiClient(token: token);
      await api.post('/notifications/$id/read', {});
      _loadNotifications();
    } catch (_) {}
  }

  Color _categoryColor(String cat) {
    switch (cat) {
      case 'ALERT': return const Color(0xFFEF4444);
      case 'WARNING': return const Color(0xFFF59E0B);
      case 'SUCCESS': return const Color(0xFF10B981);
      default: return const Color(0xFF6366F1);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('通知${_unreadCount > 0 ? ' ($_unreadCount)' : ''}'),
        actions: [
          if (_unreadCount > 0)
            TextButton(
              onPressed: _markAllRead,
              child: const Text('すべて既読', style: TextStyle(color: Colors.white, fontSize: 12)),
            ),
          IconButton(icon: const Icon(Icons.refresh), onPressed: _loadNotifications),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
              : RefreshIndicator(
                  onRefresh: _loadNotifications,
                  child: _notifications.isEmpty
                      ? const Center(
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.notifications_off_outlined, size: 64, color: Colors.grey),
                              SizedBox(height: 16),
                              Text('通知はありません', style: TextStyle(color: Colors.grey)),
                            ],
                          ),
                        )
                      : ListView.builder(
                          padding: const EdgeInsets.all(12),
                          itemCount: _notifications.length,
                          itemBuilder: (ctx, i) {
                            final n = _notifications[i] as Map<String, dynamic>;
                            final isRead = n['is_read'] as bool? ?? true;
                            final cat = n['category'] as String? ?? 'INFO';
                            final color = _categoryColor(cat);
                            return GestureDetector(
                              onTap: () { if (!isRead) _markRead(n['id'] as String); },
                              child: Container(
                                margin: const EdgeInsets.only(bottom: 8),
                                padding: const EdgeInsets.all(14),
                                decoration: BoxDecoration(
                                  color: isRead ? Colors.white : color.withOpacity(0.06),
                                  borderRadius: BorderRadius.circular(10),
                                  border: Border.all(color: isRead ? Colors.grey.withOpacity(0.2) : color.withOpacity(0.3)),
                                ),
                                child: Row(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Container(
                                      width: 8,
                                      height: 8,
                                      margin: const EdgeInsets.only(top: 6, right: 10),
                                      decoration: BoxDecoration(
                                        color: isRead ? Colors.transparent : color,
                                        shape: BoxShape.circle,
                                      ),
                                    ),
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment: CrossAxisAlignment.start,
                                        children: [
                                          Text(n['title'] as String? ?? '', style: TextStyle(fontWeight: isRead ? FontWeight.normal : FontWeight.bold, fontSize: 14)),
                                          const SizedBox(height: 4),
                                          Text(n['message'] as String? ?? '', style: const TextStyle(fontSize: 13, color: Colors.black87)),
                                          const SizedBox(height: 4),
                                          Text(
                                            _formatDate(n['created_at'] as String? ?? ''),
                                            style: const TextStyle(fontSize: 11, color: Colors.grey),
                                          ),
                                        ],
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            );
                          },
                        ),
                ),
    );
  }

  String _formatDate(String dateStr) {
    try {
      final dt = DateTime.parse(dateStr).toLocal();
      return '${dt.year}/${dt.month.toString().padLeft(2, '0')}/${dt.day.toString().padLeft(2, '0')} ${dt.hour.toString().padLeft(2, '0')}:${dt.minute.toString().padLeft(2, '0')}';
    } catch (_) {
      return dateStr;
    }
  }
}
