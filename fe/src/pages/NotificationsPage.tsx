import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Bell, Check } from "lucide-react";
import toast from "react-hot-toast";
import clsx from "clsx";

interface Notification {
  id: string;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  link: string | null;
  created_at: string;
}

export default function NotificationsPage() {
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: Notification[]; unread_count: number }>>("/notifications", { params: { per_page: 50 } });
      return res.data.data!;
    },
  });

  const readAllMutation = useMutation({
    mutationFn: async () => { await apiClient.post("/notifications/read-all"); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["notifications"] }); toast.success("すべて既読にしました"); },
  });

  const readMutation = useMutation({
    mutationFn: async (id: string) => { await apiClient.post(`/notifications/${id}/read`); },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["notifications"] }); },
  });

  const categoryColor = (cat: string) => {
    if (cat === "ALERT") return "bg-red-50 border-red-200";
    if (cat === "WARNING") return "bg-yellow-50 border-yellow-200";
    if (cat === "SUCCESS") return "bg-green-50 border-green-200";
    return "bg-blue-50 border-blue-200";
  };

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">通知</h1>
        {(data?.unread_count || 0) > 0 && (
          <button onClick={() => readAllMutation.mutate()} disabled={readAllMutation.isPending} className="flex items-center gap-2 px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">
            <Check size={16} /> すべて既読
          </button>
        )}
      </div>

      {isLoading ? (
        [...Array(5)].map((_, i) => <div key={i} className="animate-pulse h-16 bg-white rounded-xl border border-gray-200" />)
      ) : (data?.items || []).length === 0 ? (
        <div className="bg-white rounded-xl border border-gray-200 py-20 flex flex-col items-center gap-3 text-gray-400">
          <Bell size={40} />
          <p>通知はありません</p>
        </div>
      ) : (
        <div className="space-y-2">
          {data?.items.map((n) => (
            <div
              key={n.id}
              className={clsx("rounded-xl border p-4 flex gap-3 cursor-pointer transition-opacity", categoryColor(n.category), !n.is_read && "shadow-sm")}
              onClick={() => !n.is_read && readMutation.mutate(n.id)}
            >
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <p className="font-medium text-sm text-gray-900">{n.title}</p>
                  {!n.is_read && <span className="w-2 h-2 rounded-full bg-indigo-500 flex-shrink-0" />}
                </div>
                <p className="text-sm text-gray-600 mt-0.5">{n.message}</p>
                <p className="text-xs text-gray-400 mt-1">{new Date(n.created_at).toLocaleString("ja-JP")}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}