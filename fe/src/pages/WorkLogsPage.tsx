import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table, Pagination } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { Modal } from "../components/ui/Modal";
import { Plus } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";
import { useAuthStore } from "../store/auth";

interface WorkLog {
  id: string;
  user_name: string;
  project_name: string;
  work_date: string;
  hours: number;
  description: string | null;
}

interface WorkLogForm {
  user_id: string;
  project_id: string;
  work_date: string;
  hours: number;
  description: string;
}

export default function WorkLogsPage() {
  const currentUser = useAuthStore((s) => s.user);
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ["work-logs", page],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: WorkLog[]; total: number; total_pages: number }>>("/work-logs", { params: { page, per_page: 20 } });
      return res.data.data!;
    },
  });

  const { data: users } = useQuery({
    queryKey: ["users-list"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: { id: string; name: string }[] }>>("/users", { params: { per_page: 100 } });
      return res.data.data?.items || [];
    },
    enabled: currentUser?.role !== "MEMBER",
  });

  const { data: projects } = useQuery({
    queryKey: ["projects-list"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: { id: string; name: string }[] }>>("/projects", { params: { per_page: 100 } });
      return res.data.data?.items || [];
    },
  });

  const { register, handleSubmit, reset } = useForm<WorkLogForm>({
    defaultValues: {
      // MEMBERロールの場合は自分のIDを設定。フォームには含めない（hidden fieldも使用しない）
      user_id: currentUser?.id || "",
      work_date: new Date().toISOString().slice(0, 10),
      hours: 8,
    },
  });

  const createMutation = useMutation({
    mutationFn: async (d: WorkLogForm) => {
      const key = `wl-${Date.now()}-${Math.random()}`;
      // MEMBERロールの場合はuser_idを常に自分のIDに上書きしてから送信
      // （フォームにフィールドが存在しないが、defaultValuesで設定済みの値を使用）
      const payload = {
        ...d,
        hours: Number(d.hours),
        idempotency_key: key,
        // MEMBERは自分のuser_idのみ送信可能（BEでも二重チェック）
        user_id: currentUser?.role === "MEMBER" ? (currentUser?.id || d.user_id) : d.user_id,
      };
      await apiClient.post("/work-logs", payload);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["work-logs"] });
      setCreateOpen(false);
      reset();
      toast.success("工数を登録しました");
    },
    onError: () => toast.error("登録に失敗しました"),
  });

  const columns: Column<WorkLog>[] = [
    { key: "work_date", label: "日付", sortable: true },
    { key: "user_name", label: "メンバー" },
    { key: "project_name", label: "プロジェクト" },
    { key: "hours", label: "工数 (h)", render: (r) => `${r.hours}h` },
    { key: "description", label: "作業内容", render: (r) => r.description || "-" },
  ];

  const handleOpenCreate = () => {
    reset({
      // MEMBERロールの場合はuser_idをリセット時も自分のIDで固定
      user_id: currentUser?.id || "",
      work_date: new Date().toISOString().slice(0, 10),
      hours: 8,
    });
    setCreateOpen(true);
  };

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">工数登録</h1>
        <button
          onClick={handleOpenCreate}
          className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
        >
          <Plus size={16} /> 工数登録
        </button>
      </div>
      <Table columns={columns} data={data?.items || []} loading={isLoading} keyFn={(r) => r.id} />
      {data && <Pagination page={page} totalPages={data.total_pages} total={data.total} perPage={20} onPage={setPage} />}

      <Modal open={createOpen} onClose={() => { setCreateOpen(false); reset(); }} title="工数登録" size="md">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          {/* MEMBERロールの場合はユーザー選択フィールドをフォームに含めない */}
          {/* hidden fieldも使用しない（BEで自分のIDに強制される） */}
          {currentUser?.role !== "MEMBER" && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">メンバー <span className="text-red-500">*</span></label>
              <select {...register("user_id", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
                <option value="">選択してください</option>
                {users?.map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
              </select>
            </div>
          )}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">プロジェクト <span className="text-red-500">*</span></label>
            <select {...register("project_id", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
              <option value="">選択してください</option>
              {projects?.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">作業日 <span className="text-red-500">*</span></label>
            <input type="date" {...register("work_date", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">工数（時間） <span className="text-red-500">*</span></label>
            <input type="number" step="0.5" min="0.5" max="24" {...register("hours", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">作業内容</label>
            <textarea {...register("description")} rows={3} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => { setCreateOpen(false); reset(); }} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
            <button type="submit" disabled={createMutation.isPending} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg disabled:opacity-60">{createMutation.isPending ? "登録中..." : "登録"}</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
