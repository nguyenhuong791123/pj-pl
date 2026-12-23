import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table, Pagination } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { Modal } from "../components/ui/Modal";
import { Plus, Pencil } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";

interface Client {
  id: string;
  name: string;
  code: string;
  contact_name: string | null;
  contact_email: string | null;
  is_active: boolean;
  state_version: number;
}

interface ClientForm {
  name: string;
  code: string;
  contact_name: string;
  contact_email: string;
  is_active: boolean;
}

export default function ClientsPage() {
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [editItem, setEditItem] = useState<Client | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["clients", page],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: Client[]; total: number; total_pages: number }>>("/clients", { params: { page, per_page: 20 } });
      return res.data.data!;
    },
  });

  const { register, handleSubmit, reset } = useForm<ClientForm>();

  const createMutation = useMutation({
    mutationFn: async (d: ClientForm) => { await apiClient.post("/clients", d); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["clients"] }); setCreateOpen(false); reset(); toast.success("作成しました"); },
    onError: () => toast.error("作成に失敗しました"),
  });

  const updateMutation = useMutation({
    mutationFn: async (d: ClientForm & { id: string; state_version: number }) => {
      await apiClient.put(`/clients/${d.id}`, d);
    },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["clients"] }); setEditItem(null); toast.success("更新しました"); },
    onError: () => toast.error("更新に失敗しました"),
  });

  const columns: Column<Client>[] = [
    { key: "name", label: "顧客名", sortable: true },
    { key: "code", label: "コード" },
    { key: "contact_name", label: "担当者", render: (r) => r.contact_name || "-" },
    { key: "contact_email", label: "メール", render: (r) => r.contact_email || "-" },
    { key: "is_active", label: "状態", render: (r) => r.is_active ? <span className="text-green-600 text-xs">有効</span> : <span className="text-gray-400 text-xs">無効</span> },
    { key: "actions", label: "操作", render: (r) => <button onClick={() => setEditItem(r)} className="p-1.5 text-gray-400 hover:text-indigo-600"><Pencil size={14} /></button> },
  ];

  const ClientForm = ({ onSubmit, loading }: { onSubmit: (d: ClientForm) => void; loading: boolean }) => (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">顧客名 <span className="text-red-500">*</span></label>
          <input {...register("name", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">コード <span className="text-red-500">*</span></label>
          <input {...register("code", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">担当者名</label>
          <input {...register("contact_name")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">担当者メール</label>
          <input type="email" {...register("contact_email")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
        </div>
        <div className="flex items-center gap-2 mt-5">
          <input type="checkbox" {...register("is_active")} id="client_active" defaultChecked className="rounded" />
          <label htmlFor="client_active" className="text-sm text-gray-700">有効</label>
        </div>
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
        <h1 className="text-2xl font-bold text-gray-900">顧客管理</h1>
        <button onClick={() => { reset(); setCreateOpen(true); }} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"><Plus size={16} /> 新規追加</button>
      </div>
      <Table columns={columns} data={data?.items || []} loading={isLoading} keyFn={(r) => r.id} />
      {data && <Pagination page={page} totalPages={data.total_pages} total={data.total} perPage={20} onPage={setPage} />}
      <Modal open={createOpen} onClose={() => { setCreateOpen(false); reset(); }} title="顧客追加" size="md">
        <ClientForm onSubmit={(d) => createMutation.mutate(d)} loading={createMutation.isPending} />
      </Modal>
      <Modal open={!!editItem} onClose={() => { setEditItem(null); reset(); }} title="顧客編集" size="md">
        {editItem && <ClientForm onSubmit={(d) => updateMutation.mutate({ ...d, id: editItem.id, state_version: editItem.state_version })} loading={updateMutation.isPending} />}
      </Modal>
    </div>
  );
}