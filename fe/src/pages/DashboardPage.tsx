import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { Users, FolderKanban, Clock, AlertTriangle } from "lucide-react";
import { Badge } from "../components/ui/Badge";
import clsx from "clsx";

interface KPI {
  total_members: number;
  active_projects: number;
  pending_assignments: number;
  overloaded_members: number;
}

interface MonthlyData {
  month: string;
  work_hours: number;
  assignments: number;
}

interface Alert {
  type: string;
  severity: string;
  message: string;
  user_name?: string;
}

interface DashboardData {
  kpi: KPI;
  monthly_data: MonthlyData[];
  alerts: Alert[];
}

export default function DashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["dashboard"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<DashboardData>>("/dashboard");
      return res.data.data!;
    },
  });

  const kpiCards = [
    { label: "登録メンバー数", value: data?.kpi.total_members ?? "-", icon: Users, color: "text-indigo-600 bg-indigo-50" },
    { label: "進行中プロジェクト", value: data?.kpi.active_projects ?? "-", icon: FolderKanban, color: "text-blue-600 bg-blue-50" },
    { label: "承認待ちアサイン", value: data?.kpi.pending_assignments ?? "-", icon: Clock, color: "text-yellow-600 bg-yellow-50" },
    { label: "過稼働メンバー数", value: data?.kpi.overloaded_members ?? "-", icon: AlertTriangle, color: "text-red-600 bg-red-50" },
  ];

  const severityVariant = (s: string) => {
    if (s === "HIGH") return "danger";
    if (s === "MEDIUM") return "warning";
    return "info";
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">ダッシュボード</h1>
        <span className="text-sm text-gray-500">{new Date().toLocaleDateString("ja-JP", { year: "numeric", month: "long", day: "numeric" })}</span>
      </div>

      {/* KPI カード */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpiCards.map((card) => (
          <div key={card.label} className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
            {isLoading ? (
              <div className="animate-pulse space-y-3">
                <div className="h-8 bg-gray-200 rounded w-1/2" />
                <div className="h-4 bg-gray-200 rounded w-3/4" />
              </div>
            ) : (
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-gray-500">{card.label}</p>
                  <p className="text-3xl font-bold text-gray-900 mt-1">{card.value}</p>
                </div>
                <div className={clsx("p-2.5 rounded-lg", card.color)}>
                  <card.icon size={20} />
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 月別グラフ */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <h2 className="text-base font-semibold text-gray-900 mb-4">月別稼働状況（過去6ヶ月）</h2>
          {isLoading ? (
            <div className="animate-pulse h-48 bg-gray-100 rounded" />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={data?.monthly_data || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="work_hours" name="工数 (h)" fill="#6366f1" radius={[4, 4, 0, 0]} />
                <Bar dataKey="assignments" name="アサイン件数" fill="#a5b4fc" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* アラート */}
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <h2 className="text-base font-semibold text-gray-900 mb-4">アラート一覧</h2>
          {isLoading ? (
            <div className="space-y-3">
              {[...Array(3)].map((_, i) => <div key={i} className="animate-pulse h-12 bg-gray-100 rounded" />)}
            </div>
          ) : data?.alerts.length === 0 ? (
            <p className="text-sm text-gray-500 py-4 text-center">アラートはありません</p>
          ) : (
            <div className="space-y-3 max-h-64 overflow-y-auto scrollbar-thin">
              {data?.alerts.map((alert, i) => (
                <div key={i} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                  <AlertTriangle size={16} className={clsx(
                    alert.severity === "HIGH" ? "text-red-500" :
                    alert.severity === "MEDIUM" ? "text-yellow-500" : "text-blue-500"
                  )} />
                  <div className="flex-1 min-w-0">
                    <p className="text-xs text-gray-700 leading-relaxed">{alert.message}</p>
                    <Badge variant={severityVariant(alert.severity) as "default"} className="mt-1">
                      {alert.severity}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}