import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table, Pagination } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { statusBadge } from "../components/ui/Badge";
import { Modal } from "../components/ui/Modal";
import { Plus, Pencil } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";
import { useAuthStore } from "../store/auth";

interface Project {
  id: string;
  name: string;
  code: string;
  client_name: string | null;
  client_id: string;
  status: string;
  start_date: string | null;
  end_date: string | null;
  color: string;
  state_version: number;
}

interface ProjectForm {
  name: string;
  code: string;
  client_id: string;
  status: string;
  start_date: string;
  end_date: string;
  color: string;
  description: string;
  contract_amount: number;
}

export default function ProjectsPage() {
  const currentUser = useAuthStore((s) => s.user);
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [keyword, setKeyword] = useState("");
  const [createOpen, setCreateOpen] = useState(false);
  const [editItem, setEditItem] = useState<Project | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["projects", page, keyword],
    queryFn: async () => {
      const params: Record<string, string> = { page: String(page), per_page: "20" };
      if (keyword) params.keyword = keyword;
      const res = await apiClient.get<ApiResponse<{ items: Project[]; total: number; total_pages: number }>>("/projects", { params });
      return res.data.data!;
    },
  });

  const { data: clients } = useQuery({
    queryKey: ["clients-list"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: { id: string; name: string }[] }>>("/clients", { params: { per_page: 100 } });
      return res.data.data?.items || [];
    },
  });

  const { register, handleSubmit, reset } = useForm<ProjectForm>();

  const createMutation = useMutation({
    mutationFn: async (d: ProjectForm) => { await apiClient.post("/projects", d); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["projects"] }); setCreateOpen(false); reset(); toast.success("作成しました"); },
    onError: () => toast.error("作成に失敗しました"),
  });

  const updateMutation = useMutation({
    mutationFn: async (d: ProjectForm & { id: string; state_version: number }) => {
      await apiClient.put(`/projects/${d.id}`, d);
    },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["projects"] }); setEditItem(null); toast.success("更新しました"); },
    onError: () => toast.error("更新に失敗しました"),
  });

  const columns: Column<Project>[] = [
    { key: "color", label: "", render: (r) => <div className="w-3 h-3 rounded-full" style={{ backgroundColor: r.color }} /> },
    { key: "name", label: "プロジェクト名", sortable: true },
    { key: "code", label: "コード" },
    { key: "client_name", label: "顧客", render: (r) => r.client_name || "-" },
    { key: "status", label: "ステータス", render: (r) => statusBadge(r.status) },
    { key: "start_date", label: "開始日", render: (r) => r.start_date || "-" },
    { key: "end_date", label: "終了日", render: (r) => r.end_date || "-" },
    {
      key: "actions", label: "操作",
      render: (r) => (
        <button onClick={() => setEditItem(r)} className="p-1.5 text-gray-400 hover:text-indigo-600 transition-colors"><Pencil size={14} /></button>
      ),
    },
  ];

  const ProjectForm = ({ onSubmit, loading }: { onSubmit: (d: ProjectForm) => void; loading: boolean }) => (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">プロジェクト名 <span className="text-red-500">*</span></label>
          <input {...register("name", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">コード <span className="text-red-500">*</span></label>
          <input {...register("code", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">顧客 <span className="text-red-500">*</span></label>
          <select {...register("client_id", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
            <option value="">選択してください</option>
            {clients?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">ステータス</label>
          <select {...register("status")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
            <option value="PLANNING">計画中</option>
            <option value="ACTIVE">進行中</option>
            <option value="COMPLETED">完了</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">開始日</label>
          <input type="date" {...register("start_date")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">終了日</label>
          <input type="date" {...register("end_date")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        {currentUser?.role === "ADMIN" && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">契約金額（円）</label>
            <input type="number" {...register("contract_amount")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
        )}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">カラー</label>
          <input type="color" {...register("color")} defaultValue="#6366f1" className="w-full h-10 rounded-lg border border-gray-300 cursor-pointer" />
        </div>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">説明</label>
        <textarea {...register("description")} rows={3} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div className="flex justify-end gap-3">
        <button type="button" onClick={() => { setCreateOpen(false); setEditItem(null); reset(); }} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
        <button type="submit" disabled={loading} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-60">
          {loading ? "保存中..." : "保存"}
        </button>
      </div>
    </form>
  );

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">プロジェクト管理</h1>
        <button onClick={() => { reset(); setCreateOpen(true); }} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700">
          <Plus size={16} /> 新規追加
        </button>
      </div>
      <div className="flex gap-3">
        <input type="text" value={keyword} onChange={(e) => { setKeyword(e.target.value); setPage(1); }} placeholder="プロジェクト名で検索" className="px-3 py-2 border border-gray-300 rounded-lg text-sm w-64" />
      </div>
      <Table columns={columns} data={data?.items || []} loading={isLoading} keyFn={(r) => r.id} />
      {data && <Pagination page={page} totalPages={data.total_pages} total={data.total} perPage={20} onPage={setPage} />}

      <Modal open={createOpen} onClose={() => { setCreateOpen(false); reset(); }} title="プロジェクト追加" size="lg">
        <ProjectForm onSubmit={(d) => createMutation.mutate(d)} loading={createMutation.isPending} />
      </Modal>
      <Modal open={!!editItem} onClose={() => { setEditItem(null); reset(); }} title="プロジェクト編集" size="lg">
        {editItem && <ProjectForm onSubmit={(d) => updateMutation.mutate({ ...d, id: editItem.id, state_version: editItem.state_version })} loading={updateMutation.isPending} />}
      </Modal>
    </div>
  );
}