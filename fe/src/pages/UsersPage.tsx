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
  role: string;
  department_name: string | null;
  employee_type: string;
  is_active: boolean;
  contract_end_date: string | null;
  state_version: number;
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

  const { register, handleSubmit, reset, setValue } = useForm<Omit<UserRow, "id" | "department_name" | "state_version"> & { password: string; department_id: string }>();

  const { data: depts } = useQuery({
    queryKey: ["depts"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: { id: string; name: string }[] }>>("/departments");
      return res.data.data?.items || [];
    },
  });

  const createMutation = useMutation({
    mutationFn: async (d: Parameters<typeof reset>[0]) => {
      await apiClient.post("/users", d);
    },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["users"] }); setCreateOpen(false); reset(); toast.success("作成しました"); },
    onError: () => toast.error("作成に失敗しました"),
  });

  const updateMutation = useMutation({
    mutationFn: async ({ id, state_version, ...d }: UserRow & { department_id?: string }) => {
      await apiClient.put(`/users/${id}`, { ...d, state_version });
    },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["users"] }); setEditItem(null); toast.success("更新しました"); },
    onError: (e: { response?: { data?: { error?: { code?: string } } } }) => {
      if (e.response?.data?.error?.code === "CONFLICT") toast.error("他の人が変更しました。再度確認してください");
      else toast.error("更新に失敗しました");
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (item: UserRow) => {
      await apiClient.delete(`/users/${item.id}`, { params: { state_version: item.state_version } });
    },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["users"] }); setDeleteItem(null); toast.success("無効化しました"); },
    onError: () => toast.error("削除に失敗しました"),
  });

  const columns: Column<UserRow>[] = [
    { key: "name", label: "氏名", sortable: true },
    { key: "email", label: "メールアドレス" },
    { key: "role", label: "ロール", render: (r) => statusBadge(r.role) },
    { key: "department_name", label: "部署", render: (r) => r.department_name || "-" },
    { key: "employee_type", label: "種別", render: (r) => statusBadge(r.employee_type) },
    { key: "is_active", label: "状態", render: (r) => r.is_active ? <span className="text-green-600 text-xs font-medium">有効</span> : <span className="text-gray-400 text-xs">無効</span> },
    ...(currentUser?.role === "ADMIN" ? [{
      key: "actions" as const, label: "操作",
      render: (r: UserRow) => (
        <div className="flex gap-2">
          <button onClick={() => { setEditItem(r); }} className="p-1.5 text-gray-400 hover:text-indigo-600"><Pencil size={14} /></button>
          <button onClick={() => setDeleteItem(r)} className="p-1.5 text-gray-400 hover:text-red-600"><Trash2 size={14} /></button>
        </div>
      ),
    }] : []),
  ];

  const FormFields = () => (
    <div className="grid grid-cols-2 gap-4">
      {["name", "email"].map((f) => (
        <div key={FILE: fe/src/pages/UsersPage.tsx