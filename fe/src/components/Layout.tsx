import { Outlet, NavLink, useNavigate } from "react-router-dom";
import { useAuthStore } from "../store/auth";
import {
  LayoutDashboard, Users, FolderKanban, Building2, Calendar,
  Search, ClipboardList, BarChart3, FileText, Bell, LogOut,
  ChevronDown, Briefcase, GraduationCap, Shield
} from "lucide-react";
import { useState } from "react";
import clsx from "clsx";

const navItems = [
  { to: "/", icon: LayoutDashboard, label: "ダッシュボード", roles: ["ADMIN", "PM", "MEMBER"] },
  { to: "/gantt", icon: Calendar, label: "アサイン表", roles: ["ADMIN", "PM"] },
  { to: "/assignments", icon: ClipboardList, label: "アサイン申請", roles: ["ADMIN", "PM", "MEMBER"] },
  { to: "/resources", icon: Search, label: "空きリソース検索", roles: ["ADMIN", "PM"] },
  { to: "/work-logs", icon: FileText, label: "工数登録", roles: ["ADMIN", "PM", "MEMBER"] },
  { to: "/reports", icon: BarChart3, label: "レポート・粗利", roles: ["ADMIN"] },
  { label: "マスタ管理", icon: FolderKanban, roles: ["ADMIN", "PM"], children: [
    { to: "/users", icon: Users, label: "メンバー管理", roles: ["ADMIN", "PM"] },
    { to: "/projects", icon: Briefcase, label: "プロジェクト", roles: ["ADMIN", "PM"] },
    { to: "/clients", icon: Building2, label: "顧客", roles: ["ADMIN", "PM"] },
    { to: "/departments", icon: Building2, label: "部署", roles: ["ADMIN"] },
    { to: "/skills", icon: GraduationCap, label: "スキル", roles: ["ADMIN"] },
  ]},
  { to: "/audit-logs", icon: Shield, label: "監査ログ", roles: ["ADMIN"] },
];

export default function Layout() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const [masterOpen, setMasterOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const userRole = user?.role || "MEMBER";

  return (
    <div className="flex h-screen bg-gray-50">
      {/* サイドバー */}
      <aside className="w-64 bg-white border-r border-gray-200 flex flex-col shadow-sm">
        {/* ロゴ */}
        <div className="h-16 flex items-center px-6 border-b border-gray-200 bg-gradient-to-r from-indigo-600 to-indigo-700">
          <span className="text-white font-bold text-lg tracking-wide">VNEXT</span>
          <span className="text-indigo-200 text-sm ml-2">リソース管理</span>
        </div>

        {/* ナビゲーション */}
        <nav className="flex-1 py-4 overflow-y-auto scrollbar-thin">
          {navItems.map((item) => {
            if (!item.roles.includes(userRole)) return null;

            if (item.children) {
              return (
                <div key={item.label}>
                  <button
                    onClick={() => setMasterOpen(!masterOpen)}
                    className="w-full flex items-center justify-between px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-center gap-3">
                      <item.icon size={18} className="text-gray-500" />
                      <span>{item.label}</span>
                    </div>
                    <ChevronDown size={14} className={clsx("transition-transform", masterOpen && "rotate-180")} />
                  </button>
                  {masterOpen && (
                    <div className="bg-gray-50 py-1">
                      {item.children.map((child) => {
                        if (!child.roles.includes(userRole)) return null;
                        return (
                          <NavLink
                            key={child.to}
                            to={child.to}
                            className={({ isActive }) =>
                              clsx(
                                "flex items-center gap-3 pl-10 pr-4 py-2 text-sm transition-colors",
                                isActive
                                  ? "bg-indigo-50 text-indigo-700 font-medium border-r-2 border-indigo-600"
                                  : "text-gray-600 hover:bg-gray-100"
                              )
                            }
                          >
                            <child.icon size={16} />
                            <span>{child.label}</span>
                          </NavLink>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            }

            if (!item.to) return null;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  clsx(
                    "flex items-center gap-3 px-4 py-2.5 text-sm transition-colors",
                    isActive
                      ? "bg-indigo-50 text-indigo-700 font-medium border-r-2 border-indigo-600"
                      : "text-gray-700 hover:bg-gray-50"
                  )
                }
              >
                <item.icon size={18} className="flex-shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* ユーザー情報 */}
        <div className="border-t border-gray-200 p-4">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 font-medium text-sm">
              {user?.name?.charAt(0) || "U"}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">{user?.name}</p>
              <p className="text-xs text-gray-500">{user?.role}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:bg-gray-100 rounded-md transition-colors"
          >
            <LogOut size={16} />
            ログアウト
          </button>
        </div>
      </aside>

      {/* メインコンテンツ */}
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}