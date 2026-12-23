import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { Modal } from "../components/ui/Modal";
import { Plus } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";

interface Skill { id: string; name: string; category: string; }
interface SkillForm { name: string; category: string; }

export default function SkillsPage() {
  const qc = useQueryClient();
  const [createOpen, setCreateOpen] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ["skills"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: Skill[] }>>("/skills");
      return res.data.data?.items || [];
    },
  });

  const { register, handleSubmit, reset } = useForm<SkillForm>();

  const createMutation = useMutation({
    mutationFn: async (d: SkillForm) => { await apiClient.post("/skills", d); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["skills"] }); setCreateOpen(false); reset(); toast.success("作成しました"); },
    onError: () => toast.error("作成に失敗しました"),
  });

  const columns: Column<Skill>[] = [
    { key: "name", label: "スキル名" },
    { key: "category", label: "カテゴリ" },
  ];

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">スキルマスタ</h1>
        <button onClick={() => { reset(); setCreateOpen(true); }} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"><Plus size={16} /> 追加</button>
      </div>
      <Table columns={columns} data={data || []} loading={isLoading} keyFn={(r) => r.id} />
      <Modal open={createOpen} onClose={() => { setCreateOpen(false); reset(); }} title="スキル追加" size="sm">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">スキル名 <span className="text-red-500">*</span></label>
            <input {...register("name", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">カテゴリ <span className="text-red-500">*</span></label>
            <input {...register("category", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => { setCreateOpen(false); reset(); }} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
            <button type="submit" disabled={createMutation.isPending} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg disabled:opacity-60">{createMutation.isPending ? "保存中..." : "保存"}</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}