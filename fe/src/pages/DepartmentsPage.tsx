import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { Modal } from "../components/ui/Modal";
import { Plus, Pencil } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";

interface Dept { id: string; name: string; code: string; parent_id: string | null; state_version: number; }
interface DeptForm { name: string; code: string; parent_id: string; }

export default function DepartmentsPage() {
  const qc = useQueryClient();
  const [createOpen, setCreateOpen] = useState(false);
  const [editItem, setEditItem] = useState<Dept | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["departments"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: Dept[] }>>("/departments");
      return res.data.data?.items || [];
    },
  });

  const { register, handleSubmit, reset } = useForm<DeptForm>();

  const createMutation = useMutation({
    mutationFn: async (d: DeptForm) => { await apiClient.post("/departments", d); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["departments"] }); setCreateOpen(false); reset(); toast.success("作成しました"); },
    onError: () => toast.error("作成に失敗しました"),
  });

  const updateMutation = useMutation({
    mutationFn: async (d: DeptForm & { id: string; state_version: number }) => { await apiClient.put(`/departments/${d.id}`, d); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["departments"] }); setEditItem(null); toast.success("更新しました"); },
    onError: () => toast.error("更新に失敗しました"),
  });

  const columns: Column<Dept>[] = [
    { key: "name", label: "部署名" },
    { key: "code", label: "コード" },
    { key: "parent_id", label: "親部署", render: (r) => { const p = data?.find((d) => d.id === r.parent_id); return p?.name || "-"; } },
    { key: "actions", label: "操作", render: (r) => <button onClick={() => setEditItem(r)} className="p-1.5 text-gray-400 hover:text-indigo-600"><Pencil size={14} /></button> },
  ];

  const DeptForm = ({ onSubmit, loading }: { onSubmit: (d: DeptForm) => void; loading: boolean }) => (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">部署名 <span className="text-red-500">*</span></label>
        <input {...register("name", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">コード <span className="text-red-500">*</span></label>
        <input {...register("code", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">親部署</label>
        <select {...register("parent_id")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
          <option value="">なし</option>
          {data?.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select>
      </div>
      <div className="flex justify-end gap-3">
        <button type="button" onClick={() => { setCreateOpen(false); setEditItem(null); reset(); }} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
        <button type="submit" disabled={loading} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg disabled:opacity-60">{loading ? "保存中..." : "保存"}</button>
      </div>
    </form>
  );

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">部署管理</h1>
        <button onClick={() => { reset(); setCreateOpen(true); }} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"><Plus size={16} /> 新規追加</button>
      </div>
      <Table columns={columns} data={data || []} loading={isLoading} keyFn={(r) => r.id} />
      <Modal open={createOpen} onClose={() => { setCreateOpen(false); reset(); }} title="部署追加" size="sm">
        <DeptForm onSubmit={(d) => createMutation.mutate(d)} loading={createMutation.isPending} />
      </Modal>
      <Modal open={!!editItem} onClose={() => { setEditItem(null); reset(); }} title="部署編集" size="sm">
        {editItem && <DeptForm onSubmit={(d) => updateMutation.mutate({ ...d, id: editItem.id, state_version: editItem.state_version })} loading={updateMutation.isPending} />}
      </Modal>
    </div>
  );
}