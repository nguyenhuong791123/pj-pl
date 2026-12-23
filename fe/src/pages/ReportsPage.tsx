import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import clsx from "clsx";

interface ReportItem {
  project_id: string;
  project_name: string;
  total_hours: number;
  total_cost: number;
  monthly_revenue: number;
  gross_profit: number;
  margin_rate: number;
}

interface ReportSummary {
  total_revenue: number;
  total_cost: number;
  total_profit: number;
  avg_margin_rate: number;
}

interface Report {
  year: number;
  month: number;
  items: ReportItem[];
  summary: ReportSummary;
}

const fmt = (n: number) => `¥${n.toLocaleString("ja-JP")}`;

export default function ReportsPage() {
  const today = new Date();
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);

  const { data, isLoading } = useQuery({
    queryKey: ["reports", year, month],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<Report>>("/reports/gross-profit", { params: { year, month } });
      return res.data.data!;
    },
  });

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">レポート・粗利計算（ADMIN専用）</h1>
        <div className="flex gap-2">
          <select value={year} onChange={(e) => setYear(Number(e.target.value))} className="px-3 py-2 border border-gray-300 rounded-lg text-sm">
            {[today.getFullYear() - 1, today.getFullYear()].map((y) => <option key={y} value={y}>{y}年</option>)}
          </select>
          <select value={month} onChange={(e) => setMonth(Number(e.target.value))} className="px-3 py-2 border border-gray-300 rounded-lg text-sm">
            {[...Array(12)].map((_, i) => <option key={i + 1} value={i + 1}>{i + 1}月</option>)}
          </select>
        </div>
      </div>

      {/* サマリーカード */}
      {data?.summary && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: "売上合計", value: fmt(data.summary.total_revenue), color: "text-blue-700" },
            { label: "原価合計", value: fmt(data.summary.total_cost), color: "text-orange-700" },
            { label: "粗利合計", value: fmt(data.summary.total_profit), color: data.summary.total_profit >= 0 ? "text-green-700" : "text-red-700" },
            { label: "平均粗利率", value: `${data.summary.avg_margin_rate}%`, color: "text-indigo-700" },
          ].map((c) => (
            <div key={c.label} className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
              <p className="text-sm text-gray-500">{c.label}</p>
              <p className={clsx("text-2xl font-bold mt-1", c.color)}>{c.value}</p>
            </div>
          ))}
        </div>
      )}

      {/* グラフ */}
      {data?.items && data.items.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <h2 className="text-base font-semibold text-gray-900 mb-4">プロジェクト別粗利</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data.items} margin={{ bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="project_name" tick={{ fontSize: 10 }} angle={-30} textAnchor="end" />
              <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => `¥${(v / 10000).toFixed(0)}万`} />
              <Tooltip formatter={(v: number) => fmt(v)} />
              <Bar dataKey="monthly_revenue" name="売上" fill="#6366f1" radius={[4, 4, 0, 0]} />
              <Bar dataKey="total_cost" name="原価" fill="#f97316" radius={[4, 4, 0, 0]} />
              <Bar dataKey="gross_profit" name="粗利" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* テーブル */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-x-auto shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              {["プロジェクト", "工数 (h)", "売上", "原価", "粗利", "粗利率"].map((h) => (
                <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {isLoading ? (
              [...Array(5)].map((_, i) => (
                <tr key={i}><td colSpan={6} className="px-4 py-3"><div className="animate-pulse h-4 bg-gray-100 rounded" /></td></tr>
              ))
            ) : (data?.items || []).map((item) => (
              <tr key={item.project_id} className="hover:bg-gray-50">
                <td className="px-4 py-3 font-medium text-gray-900">{item.project_name}</td>
                <td className="px-4 py-3">{item.total_hours.toFixed(1)}</td>
                <td className="px-4 py-3">{fmt(item.monthly_revenue)}</td>
                <td className="px-4 py-3">{fmt(item.total_cost)}</td>
                <td className={clsx("px-4 py-3 font-semibold", item.gross_profit >= 0 ? "text-green-700" : "text-red-700")}>{fmt(item.gross_profit)}</td>
                <td className="px-4 py-3">{item.margin_rate}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}