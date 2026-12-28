import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

// react-router-dom の useNavigate をモック
const mockNavigate = vi.fn();
vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

// axios をモック
const mockPost = vi.fn();
vi.mock("axios", () => {
  const instance = {
    get: vi.fn(),
    post: mockPost,
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
    defaults: { headers: { common: {} } },
  };
  return {
    default: { create: vi.fn(() => instance) },
  };
});

// react-hot-toast をモック
vi.mock("react-hot-toast", () => ({
  default: {
    success: vi.fn(),
    error: vi.fn(),
  },
}));

import LoginPage from "./LoginPage";
import { useAuthStore } from "../store/auth";

function renderLoginPage() {
  return render(
    <MemoryRouter>
      <LoginPage />
    </MemoryRouter>
  );
}

describe("LoginPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAuthStore.setState({ token: null, user: null });
  });

  it("ログインフォームが表示される", () => {
    renderLoginPage();
    expect(screen.getByText("ログインしてください")).toBeInTheDocument();
    expect(screen.getByLabelText("メールアドレス")).toBeInTheDocument();
    expect(screen.getByLabelText("パスワード")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "ログイン" })).toBeInTheDocument();
  });

  it("VNEXTブランドロゴが表示される", () => {
    renderLoginPage();
    expect(screen.getByText("VNEXT")).toBeInTheDocument();
    expect(screen.getByText("リソース管理")).toBeInTheDocument();
  });

  it("デモアカウントボタンが表示される", () => {
    renderLoginPage();
    expect(screen.getByRole("button", { name: "ADMIN" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "PM" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "MEMBER" })).toBeInTheDocument();
  });

  it("メールアドレス未入力でエラーが表示される", async () => {
    renderLoginPage();
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));
    await waitFor(() => {
      expect(screen.getAllByText("必須です").length).toBeGreaterThanOrEqual(1);
    });
  });

  it("ログイン成功時に認証情報がセットされ、/ に遷移する", async () => {
    const demoUser = {
      id: "u1",
      email: "admin@vnext.vn",
      name: "管理者 太郎",
      role: "ADMIN",
    };
    mockPost.mockResolvedValueOnce({
      data: {
        status: "success",
        data: {
          access_token: "test-token",
          user: demoUser,
        },
      },
    });

    renderLoginPage();
    fireEvent.change(screen.getByLabelText("メールアドレス"), {
      target: { value: "admin@vnext.vn" },
    });
    fireEvent.change(screen.getByLabelText("パスワード"), {
      target: { value: "Admin1234!" },
    });
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));

    await waitFor(() => {
      expect(useAuthStore.getState().token).toBe("test-token");
      expect(useAuthStore.getState().user?.role).toBe("ADMIN");
      expect(mockNavigate).toHaveBeenCalledWith("/");
    });
  });

  it("ログイン失敗時にエラートーストが表示される", async () => {
    const toast = await import("react-hot-toast");
    mockPost.mockRejectedValueOnce({
      response: {
        data: {
          error: { message: "メールアドレスまたはパスワードが違います" },
        },
      },
    });

    renderLoginPage();
    fireEvent.change(screen.getByLabelText("メールアドレス"), {
      target: { value: "wrong@example.com" },
    });
    fireEvent.change(screen.getByLabelText("パスワード"), {
      target: { value: "WrongPass1!" },
    });
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));

    await waitFor(() => {
      expect(toast.default.error).toHaveBeenCalledWith(
        "メールアドレスまたはパスワードが違います"
      );
    });
  });

  it("ログイン中は「ログイン中...」が表示される", async () => {
    // 解決しない Promise でローディング状態を維持
    mockPost.mockReturnValueOnce(new Promise(() => {}));

    renderLoginPage();
    fireEvent.change(screen.getByLabelText("メールアドレス"), {
      target: { value: "admin@vnext.vn" },
    });
    fireEvent.change(screen.getByLabelText("パスワード"), {
      target: { value: "Admin1234!" },
    });
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "ログイン中..." })).toBeInTheDocument();
    });
  });
});
