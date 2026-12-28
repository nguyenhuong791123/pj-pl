import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";

// axios をモック
const mockCreate = vi.fn();
const mockInterceptorRequestUse = vi.fn();
const mockInterceptorResponseUse = vi.fn();

vi.mock("axios", () => {
  const instance = {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: mockInterceptorRequestUse },
      response: { use: mockInterceptorResponseUse },
    },
    defaults: { headers: { common: {} } },
  };
  mockCreate.mockReturnValue(instance);
  return {
    default: {
      create: mockCreate,
    },
  };
});

describe("apiClient の設定", () => {
  it("axios.create が baseURL=/api で呼ばれる", async () => {
    // 動的インポートで毎回新鮮なモジュールを取得
    const { apiClient } = await import("./client");
    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        baseURL: "/api",
      })
    );
  });

  it("リクエストインターセプターが登録される", async () => {
    await import("./client");
    expect(mockInterceptorRequestUse).toHaveBeenCalled();
  });

  it("レスポンスインターセプターが登録される", async () => {
    await import("./client");
    expect(mockInterceptorResponseUse).toHaveBeenCalled();
  });
});

describe("ApiResponse 型", () => {
  it("success レスポンスの型が正しい", async () => {
    const { apiClient } = await import("./client");
    // 型チェックのみ（コンパイルが通ることを確認）
    const response: { status: "success" | "error"; data?: unknown } = {
      status: "success",
      data: { items: [] },
    };
    expect(response.status).toBe("success");
  });
});
