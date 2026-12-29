import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import 'store/auth_store.dart';
import 'screens/login_screen.dart';
import 'screens/home_screen.dart';
import 'screens/assignments_screen.dart';
import 'screens/work_logs_screen.dart';
import 'screens/notifications_screen.dart';
import 'screens/profile_screen.dart';
import 'api/api_client.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final authStore = AuthStore();
  await authStore.init();
  // 保存したトークンが使えなくなったら (401) ログアウトしてログイン画面に戻す
  ApiClient.onUnauthorized = () { authStore.logout(); };
  runApp(
    ChangeNotifierProvider.value(
      value: authStore,
      child: const ResourceManagementApp(),
    ),
  );
}

class ResourceManagementApp extends StatelessWidget {
  const ResourceManagementApp({super.key});

  @override
  Widget build(BuildContext context) {
    final authStore = context.watch<AuthStore>();

    final router = GoRouter(
      initialLocation: authStore.isLoggedIn ? '/' : '/login',
      redirect: (ctx, state) {
        if (!authStore.isLoggedIn && state.matchedLocation != '/login') return '/login';
        if (authStore.isLoggedIn && state.matchedLocation == '/login') return '/';
        return null;
      },
      routes: [
        GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
        ShellRoute(
          builder: (context, state, child) => MainShell(child: child),
          routes: [
            GoRoute(path: '/', builder: (_, __) => const HomeScreen()),
            GoRoute(path: '/assignments', builder: (_, __) => const AssignmentsScreen()),
            GoRoute(path: '/work-logs', builder: (_, __) => const WorkLogsScreen()),
            GoRoute(path: '/notifications', builder: (_, __) => const NotificationsScreen()),
            GoRoute(path: '/profile', builder: (_, __) => const ProfileScreen()),
          ],
        ),
      ],
    );

    return MaterialApp.router(
      title: 'リソース管理',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF6366F1)),
        useMaterial3: true,
        fontFamily: 'Roboto',
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF6366F1),
          foregroundColor: Colors.white,
          elevation: 0,
        ),
      ),
      routerConfig: router,
      debugShowCheckedModeBanner: false,
    );
  }
}

class MainShell extends StatelessWidget {
  final Widget child;
  const MainShell({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    final location = GoRouterState.of(context).matchedLocation;

    int currentIndex = 0;
    if (location == '/assignments') currentIndex = 1;
    else if (location == '/work-logs') currentIndex = 2;
    else if (location == '/notifications') currentIndex = 3;
    else if (location == '/profile') currentIndex = 4;

    return Scaffold(
      body: child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: currentIndex,
        onDestinationSelected: (i) {
          switch (i) {
            case 0: context.go('/'); break;
            case 1: context.go('/assignments'); break;
            case 2: context.go('/work-logs'); break;
            case 3: context.go('/notifications'); break;
            case 4: context.go('/profile'); break;
          }
        },
        destinations: const [
          NavigationDestination(icon: Icon(Icons.dashboard_outlined), selectedIcon: Icon(Icons.dashboard), label: 'ホーム'),
          NavigationDestination(icon: Icon(Icons.assignment_outlined), selectedIcon: Icon(Icons.assignment), label: 'アサイン'),
          NavigationDestination(icon: Icon(Icons.access_time_outlined), selectedIcon: Icon(Icons.access_time), label: '工数'),
          NavigationDestination(icon: Icon(Icons.notifications_outlined), selectedIcon: Icon(Icons.notifications), label: '通知'),
          NavigationDestination(icon: Icon(Icons.person_outline), selectedIcon: Icon(Icons.person), label: 'マイページ'),
        ],
      ),
    );
  }
}
