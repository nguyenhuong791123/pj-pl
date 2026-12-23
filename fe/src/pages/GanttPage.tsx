import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { format, addMonths, startOfMonth } from "date-fns";
import { ChevronLeft, ChevronRight } from "lucide-react";
import clsx from "clsx";

interface GanttBar {
  assignment_id: string;
  project_name: string;
  color: string;
  start_date: string;
  end_date: string;
  allocation_pct: number;
  is_confirmed: boolean;
  offset_pct: number;
  width_pct: number;
}

interface GanttRow {
  member_id: string;
  member_name: string;
  bars: GanttBar[];
}

interface GanttData {
  rows: GanttRow[];
  time_range: { label: string; date: string }[];
}

export default function GanttPage() {
  const [startDate, setStartDate] = useState(startOfMonth(new Date()));

  const endDate = addMonths(startDate, 6);

  const { data, isLoading } = useQuery({
    queryKey: ["gantt", startDate.toISOString()],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<GanttData>>("/assignments/gantt", {
        params: {
          start_date: format(startDate, "yyyy-MM-dd"),
          end_date: format(endDate, "yyyy-MM-dd"),
        },
      });
      return res.data.data!;
    },
  });

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">アサイン表（ガントチャート）</h1>
        <div className="flex items-center gap-3">
          <button onClick={() => setStartDate(addMonths(startDate, -1))} className="p-1.5 border border-gray-300 rounded-lg hover:bg-gray-50">
            <ChevronLeft size={16} />
          </button>
          <span className="text-sm font-medium text-gray-700">
            {format(startDate, "yyyy年MM月")} 〜 {format(endDate, "yyyy年MM月")}
          </span>
          <button onClick={() => setStartDate(addMonths(startDate, 1))} className="p-1.5 border border-gray-300 rounded-lg hover:bg-gray-50">
            <ChevronRight size={16} />
          </button>
        </div>
      </div>

      {/* 凡例 */}
      <div className="flex gap-4 text-xs text-gray-600">
        <div className="flex items-center gap-1.5"><div className="w-4 h-3 bg-indigo-500 rounded opacity-90" /> 確定</div>
        <div className="flex items-center gap-1.5"><div className="w-4 h-3 bg-indigo-200 rounded border border-dashed border-indigo-400" /> 仮</div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        {isLoading ? (
          <div className="p-8 text-center text-gray-400">読み込み中...</div>
        ) : (
          <div className="overflow-x-auto">
            <div style={{ minWidth: "900px" }}>
              {/* ヘッダー: 月ラベル */}
              <div className="flex border-b border-gray-200 bg-gray-50">
                <div className="w-48 flex-shrink-0 px-4 py-3 text-xs font-semibold text-gray-600 border-r border-gray-200">メンバー</div>
                <div className="flex-1 relative h-10">
                  {data?.time_range.map((t, i) => (
                    <div
                      key={i}
                      className="absolute top-0 bottom-0 flex items-center border-r border-gray-200 text-xs text-gray-600 font-medium px-2"
                      style={{
                        left: `${(i / (data.time_range.length || 1)) * 100}%`,
                        width: `${100 / (data.time_range.length || 1)}%`,
                      }}
                    >
                      {t.label}
                    </div>
                  ))}
                </div>
              </div>

              {/* 行 */}
              {(data?.rows || []).map((row) => (
                <div key={row.member_id} className="flex border-b border-gray-100 hover:bg-gray-50 transition-colors" style={{ minHeight: "44px" }}>
                  <div className="w-48 flex-shrink-0 px-4 py-3 text-sm text-gray-700 border-r border-gray-100 flex items-center">
                    {row.member_name}
                  </div>
                  <div className="flex-1 relative py-2">
                    {row.bars.map((bar, bi) => (
                      <div
                        key={bi}
                        className={clsx(
                          "absolute top-2 bottom-2 rounded flex items-center px-2 text-xs text-white overflow-hidden group cursor-default",
                          bar.is_confirmed ? "opacity-90" : "opacity-60 border border-dashed border-current"
                        )}
                        style={{
                          left: `${bar.offset_pct}%`,
                          width: `${Math.max(bar.width_pct, 2)}%`,
                          backgroundColor: bar.color,
                        }}
                        title={`${bar.project_name} (${bar.allocation_pct}%)`}
                      >
                        <span className="truncate">{bar.project_name}</span>
                        <span className="ml-1 opacity-80">{bar.allocation_pct}%</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}

              {(!data?.rows || data.rows.length === 0) && (
                <div className="py-16 text-center text-gray-400">データがありません</div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}