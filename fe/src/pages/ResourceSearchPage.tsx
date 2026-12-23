import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ApiResponse } from "../api/client";
import { Search } from "lucide-react";
import { Badge } from "../components/ui/Badge";
import clsx from "clsx";

interface ResourceResult {
  member_id: string;
  name: string;
  available_hours: number;
  utilization_pct: number;
  matched_skills: string[];
}

export default function ResourceSearchPage() {
  const [startDate, setStartDate] = useState(new Date().toISOString().slice(0, 10));
  const [endDate, setEndDate] = useState(
    new Date(Date.now() + 30 * 86400000).toISOString().slice(0, 10)
  );
  const [skills, setSkills] = useState("");
  const [maxUtil, setMaxUtil] = useState(100);
  const [searched, setSearched] = useState(false);

  const { data, isLoading, refetch } = useQuery({
    queryKey: ["resource-search", startDate, endDate, skills, maxUtil],
    queryFn: async () => {
      const res = await apiClient.get<ApiResponse<{ items: ResourceResult[] }>>("/resources/search", {
        params: { start_date: startDate, end_date: endDate, required_skills: skills || undefined, max_utilization: maxUtil },
      });
      return res.data.data!;
    },
    enabled: false,
  });

  const handleSearch = () => {
    setSearched(true);
    refetch();
  };

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">空きリソース検索</h1>

      <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">期間（開始）</label>
            <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">期間（終了）</label>
            <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">スキル（カンマ区切り）</label>
            <input type="text" value={skills} onChange={(e) => setSkills(e.target.value)} placeholder="React, Python" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">最大稼働率 (%)</label>
            <input type="number" value={maxUtil} onChange={(e) => setMaxUtil(Number(e.target.value))} min={0} max={200} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
        </div>
        <button
          onClick={handleSearch}
          className="flex items-center gap-2 px-6 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
        >
          <Search size={16} /> 検索
        </button>
      </div>

      {searched && (
        <div className="space-y-3">
          {isLoading ? (
            [...Array(5)].map((_, i) => <div key={i} className="animate-pulse h-16 bg-white rounded-xl border border-gray-200" />)
          ) : (data?.items || []).length === 0 ? (
            <div className="bg-white rounded-xl border border-gray-200 py-16 text-center text-gray-400">条件に合うメンバーが見つかりません</div>
          ) : (
            (data?.items || []).map((item) => (
              <div key={item.member_id} className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm flex items-center gap-4">
                <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 font-bold text-sm flex-shrink-0">
                  {item.name.charAt(0)}
                </div>
                <div className="flex-1">
                  <p className="font-medium text-gray-900">{item.name}</p>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {item.matched_skills.map((s) => <Badge key={s} variant="secondary">{s}</Badge>)}
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-500">稼働率</p>
                  <p className={clsx("text-lg font-bold", item.utilization_pct >= 100 ? "text-red-600" : item.utilization_pct >= 80 ? "text-yellow-600" : "text-green-600")}>
                    {item.utilization_pct.toFixed(1)}%
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-500">空き時間</p>
                  <p className="text-lg font-bold text-gray-900">{item.available_hours.toFixed(0)}h</p>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}