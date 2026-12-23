import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table, Pagination } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { Badge, statusBadge } from "../components/ui/Badge";
import { Modal, ConfirmModal } from "../components/ui/Modal";
import { Plus, ChevronDown } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";
import { useAuthStore } from "../store/auth";
import { format } from "date-fns";

interface Assignment {
  id: string;
  user_id: string;
  user_name: string;
  project_id: string;
  project_name: string;
  start_date: string;
  end_date: string;
  allocation_pct: number;
  status: string;
  is_simulated: boolean;
  note: string | null;
  state_version: number;
}

interface AssignmentForm {
  user_id: string;
  project_id: string;
  start_date: string;
  end_date: string;
  allocation_pct: number;
  is_simulated: boolean;
  note: string;
  idempotency_key: string;
}

export default function AssignmentsPage() {
  const user = useAuthStore((s) => s.user);
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [createOpen, setCreateOpen] = useState(false);
  const [statusModalItem, setStatusModalItem] = useState<Assignment | null>(null);
  const [nextStatus, setNextStatus] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["assignments", page, statusFilter],
    queryFn: async () => {
      const params: Record<string, string> = { page: String(page), per_page: "20" };
      if (statusFilter) params.status = statusFilter;
      const res = await apiClient.get<ApiResponse<{ items: Assignment[]; total: number; total_pages: number }>>("/assignments", { params });
      return res.data.data!;
    },
  });

  const { data: users } = useQuery({
    queryKey: ["users-list"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: { id: string; name: string }[] }>>("/users", { params: { per_page: 100 } });
      return res.data.data?.items || [];
    },
  });

  const { data: projects } = useQuery({
    queryKey: ["projects-list"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: { id: string; name: string }[] }>>("/projects", { params: { per_page: 100 } });
      return res.data.data?.items || [];
    },
  });

  const { register, handleSubmit, reset } = useForm<AssignmentForm>();

  const createMutation = useMutation({
    mutationFn: async (data: AssignmentForm) => {
      const key = `assign-${Date.now()}-${Math.random()}`;
      await apiClient.post("/assignments", { ...data, idempotency_key: key, allocation_pct: Number(data.allocation_pct) });
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["assignments"] });
      setCreateOpen(false);
      reset();
      toast.success("アサインを作成しました");
    },
    onError: () => toast.error("作成に失敗しました"),
  });

  const statusMutation = useMutation({
    mutationFn: async ({ id, status, state_version }: { id: string; status: string; state_version: number }) => {
      const res = await apiClient.post<ApiResponse<Assignment>>(`/assignments/${id}/status`, { status, state_version });
      if (res.data.status === "error") throw new Error(res.data.error?.message);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["assignments"] });
      setStatusModalItem(null);
      toast.success("ステータスを更新しました");
    },
    onError: (e: Error) => toast.error(e.message || "更新に失敗しました"),
  });

  const NEXT_STATUS_MAP: Record<string, { label: string; next: string }[]> = {
    DRAFT: [{ label: "申請", next: "PENDING" }, { label: "キャンセル", next: "CANCELLED" }],
    PENDING: user?.role === "ADMIN"
      ? [{ label: "承認", next: "APPROVED" }, { label: "却下", next: "REJECTED" }]
      : [{ label: "キャンセル", next: "CANCELLED" }],
    APPROVED: [{ label: "完了", next: "COMPLETED" }, { label: "キャンセル", next: "CANCELLED" }],
    REJECTED: [{ label: "下書きに戻す", next: "DRAFT" }],
  };

  const columns: Column<Assignment>[] = [
    { key: "user_name", label: "メンバー", sortable: true },
    { key: "project_name", label: "プロジェクト" },
    { key: "start_date", label: "開始日", render: (r) => r.start_date },
    { key: "end_date", label: "終了日", render: (r) => r.end_date },
    { key: "allocation_pct", label: "稼働率", render: (r) => `${r.allocation_pct}%` },
    { key: "is_simulated", label: "種別", render: (r) => r.is_simulated ? <Badge variant="secondary">仮</Badge> : <Badge variant="default">確定</Badge> },
    { key: "status", label: "ステータス", render: (r) => statusBadge(r.status) },
    {
      key: "actions", label: "操作",
      render: (r) => {
        const actions = NEXT_STATUS_MAP[r.status] || [];
        if (actions.length === 0) return null;
        return (
          <div className="flex gap-1">
            {actions.map((a) => (
              <button
                key={a.next}
                onClick={() => { setStatusModalItem(r); setNextStatus(a.next); }}
                className="px-2 py-1 text-xs bg-indigo-50 text-indigo-700 rounded hover:bg-indigo-100"
              >
                {a.label}
              </button>
            ))}
          </div>
        );
      },
    },
  ];

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">アサイン申請・承認</h1>
        {user?.role !== "MEMBER" && (
          <button
            onClick={() => setCreateOpen(true)}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
          >
            <Plus size={16} /> 新規申請
          </button>
        )}
      </div>

      {/* フィルター */}
      <div className="flex gap-3">
        <select
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="">すべてのステータス</option>
          {["DRAFT", "PENDING", "APPROVED", "REJECTED", "COMPLETED", "CANCELLED"].map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>

      <Table
        columns={columns}
        data={data?.items || []}
        loading={isLoading}
        keyFn={(r) => r.id}
        emptyMessage="アサインがありません"
      />
      {data && (
        <Pagination page={page} totalPages={data.total_pages} total={data.total} perPage={20} onPage={setPage} />
      )}

      {/* 作成モーダル */}
      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="アサイン申請" size="lg">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">メンバー <span className="text-red-500">*</span></label>
              <select {...register("user_id", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
                <option value="">選択してください</option>
                {users?.map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">プロジェクト <span className="text-red-500">*</span></label>
              <select {...register("project_id", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
                <option value="">選択してください</option>
                {projects?.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">開始日 <span className="text-red-500">*</span></label>
              <input type="date" {...register("start_date", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">終了日 <span className="text-red-500">*</span></label>
              <input type="date" {...register("end_date", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">稼働率 (%)</label>
              <input type="number" {...register("allocation_pct")} defaultValue={100} min={10} max={200} step={10} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
            </div>
            <div className="flex items-center gap-2 mt-6">
              <input type="checkbox" {...register("is_simulated")} id="is_simulated" className="rounded" />
              <label htmlFor="is_simulated" className="text-sm text-gray-700">仮アサイン（シミュレーション）</label>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">備考</label>
            <textarea {...register("note")} rows={3} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setCreateOpen(false)} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
            <button type="submit" disabled={createMutation.isPending} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-60">
              {createMutation.isPending ? "送信中..." : "申請する"}
            </button>
          </div>
        </form>
      </Modal>

      {/* ステータス変更確認 */}
      <ConfirmModal
        open={!!statusModalItem}
        onClose={() => setStatusModalItem(null)}
        onConfirm={() => {
          if (statusModalItem) {
            statusMutation.mutate({ id: statusModalItem.id, status: nextStatus, state_version: statusModalItem.state_version });
          }
        }}
        title="ステータス変更の確認"
        message={`${statusModalItem?.user_name} のアサインを「${nextStatus}」に変更しますか？`}
        loading={statusMutation.isPending}
        danger={nextStatus === "CANCELLED" || nextStatus === "REJECTED"}
      />
    </div>
  );
}