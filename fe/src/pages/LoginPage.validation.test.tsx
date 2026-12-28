import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

const mockNavigate = vi.fn();
vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return { ...actual, useNavigate: () => mockNavigate };
});

const mockPost = vi.fn();
vi.mock("axios", () => {
  const instance = {
    get: vi.fn(),
    post: mockPost,
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: { request: { use: vi.fn() }, response: { use: vi.fn() } },
    defaults: { headers: { common: {} } },
  };
  return { default: { create: vi.fn(() => instance) } };
});

vi.mock("react-hot-toast", () => ({
  default: { success: vi.fn(), error: vi.fn() },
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

describe("LoginPage 入力検証", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAuthStore.setState({ token: null, user: null });
  });

  it("メールとパスワード両方未入力でエラーが2件表示される", async () => {
    renderLoginPage();
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));
    await waitFor(() => {
      const errors = screen.getAllByText("必須です");
      expect(errors.length).toBe(2);
    });
  });

  it("メールのみ未入力でエラーが表示される", async () => {
    renderLoginPage();
    fireEvent.change(screen.getByLabelText("パスワード"), {
      target: { value: "somepassword" },
    });
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));
    await waitFor(() => {
      expect(screen.getByText("必須です")).toBeInTheDocument();
    });
  });

  it("パスワードのみ未入力でエラーが表示される", async () => {
    renderLoginPage();
    fireEvent.change(screen.getByLabelText("メールアドレス"), {
      target: { value: "test@example.com" },
    });
    fireEvent.click(screen.getByRole("button", { name: "ログイン" }));
    await waitFor(() => {
      expect(screen.getByText("必須です")).toBeInTheDocument();
    });
  });

  it("ADMINデモアカウントボタンでフォームに値がセットされ送信される", async () => {
    mockPost.mockResolvedValueOnce({
      data: {
        status: "success",
        data: {
          access_token: "token",
          user: { id: "1", email: "admin@vnext.vn", name: "管理者", role: "ADMIN" },
        },
      },
    });

    renderLoginPage();
    fireEvent.click(screen.getByRole("button", { name: "ADMIN" }));

    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith(
        expect.stringContaining("/auth/login"),
        expect.objectContaining({ email: "admin@vnext.vn" })
      );
    });
  });
});
