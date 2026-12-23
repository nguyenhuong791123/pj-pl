import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Table, Pagination } from "../components/ui/Table";
import type { Column } from "../components/ui/Table";
import { statusBadge } from "../components/ui/Badge";
import { Modal, ConfirmModal } from "../components/ui/Modal";
import { Plus, Pencil, Trash2 } from "lucide-react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";
import { useAuthStore } from "../store/auth";

interface UserRow {
  id: string;
  email: string;
  name: string;
  name_kana: string | null;
  role: string;
  department_id: string | null;
  department_name: string | null;
  employee_type: string;
  is_active: boolean;
  contract_end_date: string | null;
  capacity_hours_per_day: number;
  state_version: number;
}

interface UserFormData {
  name: string;
  name_kana: string;
  email: string;
  role: string;
  department_id: string;
  employee_type: string;
  capacity_hours_per_day: number;
  is_active: boolean;
  contract_end_date: string;
  password: string;
}

interface DeptItem {
  id: string;
  name: string;
}

export default function UsersPage() {
  const currentUser = useAuthStore((s) => s.user);
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [keyword, setKeyword] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [createOpen, setCreateOpen] = useState(false);
  const [editItem, setEditItem] = useState<UserRow | null>(null);
  const [deleteItem, setDeleteItem] = useState<UserRow | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["users", page, keyword, roleFilter],
    queryFn: async () => {
      const params: Record<string, string> = { page: String(page), per_page: "20" };
      if (keyword) params.keyword = keyword;
      if (roleFilter) params.role = roleFilter;
      const res = await apiClient.get<ApiResponse<{ items: UserRow[]; total: number; total_pages: number }>>("/users", { params });
      return res.data.data!;
    },
  });

  const { data: depts } = useQuery({
    queryKey: ["depts"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: DeptItem[] }>>("/departments");
      return res.data.data?.items || [];
    },
  });

  const { register, handleSubmit, reset } = useForm<UserFormData>({
    defaultValues: {
      role: "MEMBER",
      employee_type: "EMPLOYEE",
      capacity_hours_per_day: 8,
      is_active: true,
    },
  });

  const createMutation = useMutation({
    mutationFn: async (d: UserFormData) => {
      const payload: Record<string, unknown> = {
        name: d.name,
        name_kana: d.name_kana || null,
        email: d.email,
        role: d.role,
        department_id: d.department_id || null,
        employee_type: d.employee_type,
        capacity_hours_per_day: Number(d.capacity_hours_per_day),
        is_active: d.is_active,
        contract_end_date: d.contract_end_date || null,
        password: d.password || null,
      };
      await apiClient.post("/users", payload);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["users"] });
      setCreateOpen(false);
      reset();
      toast.success("作成しました");
    },
    onError: () => toast.error("作成に失敗しました"),
  });

  const updateMutation = useMutation({
    mutationFn: async (d: UserFormData & { id: string; state_version: number }) => {
      const payload: Record<string, unknown> = {
        name: d.name,
        name_kana: d.name_kana || null,
        role: d.role,
        department_id: d.department_id || null,
        employee_type: d.employee_type,
        capacity_hours_per_day: Number(d.capacity_hours_per_day),
        is_active: d.is_active,
        contract_end_date: d.contract_end_date || null,
        state_version: d.state_version,
      };
      await apiClient.put(`/users/${d.id}`, payload);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["users"] });
      setEditItem(null);
      toast.success("更新しました");
    },
    onError: (e: { response?: { data?: { error?: { code?: string } } } }) => {
      if (e.response?.data?.error?.code === "CONFLICT") {
        toast.error("他の人が変更しました。再度確認してください");
      } else {
        toast.error("更新に失敗しました");
      }
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (item: UserRow) => {
      await apiClient.delete(`/users/${item.id}`, { params: { state_version: item.state_version } });
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["users"] });
      setDeleteItem(null);
      toast.success("無効化しました");
    },
    onError: () => toast.error("削除に失敗しました"),
  });

  const columns: Column<UserRow>[] = [
    { key: "name", label: "氏名", sortable: true },
    { key: "email", label: "メールアドレス" },
    { key: "role", label: "ロール", render: (r) => statusBadge(r.role) },
    { key: "department_name", label: "部署", render: (r) => r.department_name || "-" },
    { key: "employee_type", label: "種別", render: (r) => statusBadge(r.employee_type) },
    {
      key: "is_active", label: "状態",
      render: (r) => r.is_active
        ? <span className="text-green-600 text-xs font-medium">有効</span>
        : <span className="text-gray-400 text-xs">無効</span>,
    },
    ...(currentUser?.role === "ADMIN" ? [{
      key: "actions" as const, label: "操作",
      render: (r: UserRow) => (
        <div className="flex gap-2">
          <button
            onClick={() => {
              reset({
                name: r.name,
                name_kana: r.name_kana || "",
                email: r.email,
                role: r.role,
                department_id: r.department_id || "",
                employee_type: r.employee_type,
                capacity_hours_per_day: r.capacity_hours_per_day,
                is_active: r.is_active,
                contract_end_date: r.contract_end_date || "",
                password: "",
              });
              setEditItem(r);
            }}
            className="p-1.5 text-gray-400 hover:text-indigo-600"
          >
            <Pencil size={14} />
          </button>
          <button
            onClick={() => setDeleteItem(r)}
            className="p-1.5 text-gray-400 hover:text-red-600"
          >
            <Trash2 size={14} />
          </button>
        </div>
      ),
    }] : []),
  ];

  const UserFormFields = () => (
    <div className="grid grid-cols-2 gap-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">氏名 <span className="text-red-500">*</span></label>
        <input {...register("name", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">氏名（カナ）</label>
        <input {...register("name_kana")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">メールアドレス <span className="text-red-500">*</span></label>
        <input type="email" {...register("email", { required: true })} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">パスワード</label>
        <input type="password" {...register("password")} placeholder="新規作成時のみ入力" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">ロール</label>
        <select {...register("role")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
          <option value="MEMBER">MEMBER</option>
          <option value="PM">PM</option>
          <option value="ADMIN">ADMIN</option>
        </select>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">種別</label>
        <select {...register("employee_type")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
          <option value="EMPLOYEE">社員</option>
          <option value="BP">BP</option>
        </select>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">部署</label>
        <select {...register("department_id")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
          <option value="">なし</option>
          {depts?.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">1日稼働時間</label>
        <input type="number" step="0.5" min="1" max="24" {...register("capacity_hours_per_day")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">契約終了日（BPのみ）</label>
        <input type="date" {...register("contract_end_date")} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
      </div>
      <div className="flex items-center gap-2 mt-5">
        <input type="checkbox" {...register("is_active")} id="user_active" className="rounded" />
        <label htmlFor="user_active" className="text-sm text-gray-700">有効</label>
      </div>
    </div>
  );

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">メンバー管理</h1>
        {currentUser?.role === "ADMIN" && (
          <button
            onClick={() => { reset({ role: "MEMBER", employee_type: "EMPLOYEE", capacity_hours_per_day: 8, is_active: true }); setCreateOpen(true); }}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
          >
            <Plus size={16} /> 新規追加
          </button>
        )}
      </div>

      <div className="flex gap-3">
        <input
          type="text"
          value={keyword}
          onChange={(e) => { setKeyword(e.target.value); setPage(1); }}
          placeholder="氏名・メールで検索"
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm w-64"
        />
        <select
          value={roleFilter}
          onChange={(e) => { setRoleFilter(e.target.value); setPage(1); }}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="">すべてのロール</option>
          <option value="ADMIN">ADMIN</option>
          <option value="PM">PM</option>
          <option value="MEMBER">MEMBER</option>
        </select>
      </div>

      <Table columns={columns} data={data?.items || []} loading={isLoading} keyFn={(r) => r.id} />
      {data && (
        <Pagination page={page} totalPages={data.total_pages} total={data.total} perPage={20} onPage={setPage} />
      )}

      {/* 新規作成モーダル */}
      <Modal open={createOpen} onClose={() => { setCreateOpen(false); reset(); }} title="メンバー追加" size="lg">
        <form
          onSubmit={handleSubmit((d) => createMutation.mutate(d))}
          className="space-y-4"
        >
          <UserFormFields />
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => { setCreateOpen(false); reset(); }} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
            <button type="submit" disabled={createMutation.isPending} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg disabled:opacity-60">
              {createMutation.isPending ? "保存中..." : "保存"}
            </button>
          </div>
        </form>
      </Modal>

      {/* 編集モーダル */}
      <Modal open={!!editItem} onClose={() => { setEditItem(null); reset(); }} title="メンバー編集" size="lg">
        {editItem && (
          <form
            onSubmit={handleSubmit((d) => updateMutation.mutate({ ...d, id: editItem.id, state_version: editItem.state_version }))}
            className="space-y-4"
          >
            <UserFormFields />
            <div className="flex justify-end gap-3">
              <button type="button" onClick={() => { setEditItem(null); reset(); }} className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">キャンセル</button>
              <button type="submit" disabled={updateMutation.isPending} className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg disabled:opacity-60">
                {updateMutation.isPending ? "保存中..." : "保存"}
              </button>
            </div>
          </form>
        )}
      </Modal>

      {/* 削除確認 */}
      <ConfirmModal
        open={!!deleteItem}
        onClose={() => setDeleteItem(null)}
        onConfirm={() => { if (deleteItem) deleteMutation.mutate(deleteItem); }}
        title="メンバーの無効化"
        message={`${deleteItem?.name} を無効化しますか？この操作は元に戻せません。`}
        confirmLabel="無効化"
        danger
        loading={deleteMutation.isPending}
      />
    </div>
  );
}
