import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table, Pagination } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";

interface AuditLog {
  id: string;
  user_name: string | null;
  action: string;
  target_table: string;
  target_id: string | null;
  ip_address: string | null;
  created_at: string;
  before_json: string | null;
  after_json: string | null;
}

export default function AuditLogsPage() {
  const [page, setPage] = useState(1);
  const [action, setAction] = useState("");
  const [targetTable, setTargetTable] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["audit-logs", page, action, targetTable],
    queryFn: async () => {
      const params: Record<string, string> = { page: String(page), per_page: "20" };
      if (action) params.action = action;
      if (targetTable) params.target_table = targetTable;
      const res = await apiClient.get<ApiResponse<{ items: AuditLog[]; total: number; total_pages: number }>>("/audit-logs", { params });
      return res.data.data!;
    },
  });

  const columns: Column<AuditLog>[] = [
    { key: "created_at", label: "日時", render: (r) => new Date(r.created_at).toLocaleString("ja-JP") },
    { key: "user_name", label: "操作者", render: (r) => r.user_name || "システム" },
    { key: "action", label: "操作種別", render: (r) => <code className="text-xs bg-gray-100 px-1.5 py-0.5 rounded">{r.action}</code> },
    { key: "target_table", label: "対象テーブル", render: (r) => <code className="text-xs bg-blue-50 text-blue-700 px-1.5 py-0.5 rounded">{r.target_table}</code> },
    { key: "target_id", label: "対象ID", render: (r) => <span className="text-xs text-gray-500">{r.target_id ? r.target_id.slice(0, 8) + "..." : "-"}</span> },
    { key: "ip_address", label: "IPアドレス", render: (r) => r.ip_address || "-" },
  ];

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">監査ログ（ADMIN専用）</h1>
      <div className="flex gap-3">
        <input type="text" value={action} onChange={(e) => { setAction(e.target.value); setPage(1); }} placeholder="操作種別（例: LOGIN）" className="px-3 py-2 border border-gray-300 rounded-lg text-sm w-48" />
        <input type="text" value={targetTable} onChange={(e) => { setTargetTable(e.target.value); setPage(1); }} placeholder="テーブル名（例: users）" className="px-3 py-2 border border-gray-300 rounded-lg text-sm w-48" />
      </div>
      <Table columns={columns} data={data?.items || []} loading={isLoading} keyFn={(r) => r.id} />
      {data && <Pagination page={page} totalPages={data.total_pages} total={data.total} perPage={20} onPage={setPage} />}
    </div>
  );
}