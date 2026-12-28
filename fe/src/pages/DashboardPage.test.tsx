import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";

// axios をモック
const mockGet = vi.fn();
vi.mock("axios", () => {
  const instance = {
    get: mockGet,
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
    defaults: { headers: { common: {} } },
  };
  return { default: { create: vi.fn(() => instance) } };
});

// recharts をモック（SVG 描画をスキップ）
vi.mock("recharts", () => ({
  BarChart: ({ children }: { children: React.ReactNode }) => <div data-testid="bar-chart">{children}</div>,
  Bar: () => <div />,
  XAxis: () => <div />,
  YAxis: () => <div />,
  CartesianGrid: () => <div />,
  Tooltip: () => <div />,
  ResponsiveContainer: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  Legend: () => <div />,
}));

import DashboardPage from "./DashboardPage";

const mockDashboardData = {
  status: "success",
  data: {
    kpi: {
      total_members: 35,
      active_projects: 12,
      pending_assignments: 3,
      overloaded_members: 2,
    },
    monthly_data: [
      { month: "2026年07月", work_hours: 320, assignments: 15 },
      { month: "2026年08月", work_hours: 280, assignments: 12 },
    ],
    alerts: [
      {
        type: "OVERLOAD",
        severity: "HIGH",
        message: "田中 太郎 の稼働率が 125% です（過稼働）",
        user_name: "田中 太郎",
      },
      {
        type: "PENDING_APPROVAL",
        severity: "LOW",
        message: "3 件のアサインが承認待ちです",
      },
    ],
  },
};

function renderDashboard() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    </QueryClientProvider>
  );
}

describe("DashboardPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockGet.mockResolvedValue({ data: mockDashboardData });
  });

  it("ページタイトルが表示される", () => {
    renderDashboard();
    expect(screen.getByText("ダッシュボード")).toBeInTheDocument();
  });

  it("KPI カードのラベルが表示される", () => {
    renderDashboard();
    expect(screen.getByText("登録メンバー数")).toBeInTheDocument();
    expect(screen.getByText("進行中プロジェクト")).toBeInTheDocument();
    expect(screen.getByText("承認待ちアサイン")).toBeInTheDocument();
    expect(screen.getByText("過稼働メンバー数")).toBeInTheDocument();
  });

  it("API 取得後に KPI 数値が表示される", async () => {
    renderDashboard();
    await waitFor(() => {
      expect(screen.getByText("35")).toBeInTheDocument();
      expect(screen.getByText("12")).toBeInTheDocument();
      expect(screen.getByText("3")).toBeInTheDocument();
      expect(screen.getByText("2")).toBeInTheDocument();
    });
  });

  it("月別稼働状況のセクションが表示される", async () => {
    renderDashboard();
    await waitFor(() => {
      expect(screen.getByText("月別稼働状況（過去6ヶ月）")).toBeInTheDocument();
    });
  });

  it("アラート一覧のセクションが表示される", async () => {
    renderDashboard();
    await waitFor(() => {
      expect(screen.getByText("アラート一覧")).toBeInTheDocument();
    });
  });

  it("アラートの内容が表示される", async () => {
    renderDashboard();
    await waitFor(() => {
      expect(
        screen.getByText("田中 太郎 の稼働率が 125% です（過稼働）")
      ).toBeInTheDocument();
    });
  });

  it("アラートがない場合のメッセージが表示される", async () => {
    mockGet.mockResolvedValueOnce({
      data: {
        ...mockDashboardData,
        data: { ...mockDashboardData.data, alerts: [] },
      },
    });
    renderDashboard();
    await waitFor(() => {
      expect(screen.getByText("アラートはありません")).toBeInTheDocument();
    });
  });
});
