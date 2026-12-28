import { describe, it, expect, beforeEach } from "vitest";
import { useAuthStore } from "./auth";

describe("useAuthStore", () => {
  beforeEach(() => {
    useAuthStore.setState({ token: null, user: null });
  });

  it("初期状態は token=null, user=null", () => {
    const { token, user } = useAuthStore.getState();
    expect(token).toBeNull();
    expect(user).toBeNull();
  });

  it("setAuth でトークンとユーザーが設定される", () => {
    const demoUser = {
      id: "user-1",
      email: "admin@vnext.vn",
      name: "管理者",
      role: "ADMIN" as const,
    };
    useAuthStore.getState().setAuth("my-token", demoUser);
    const { token, user } = useAuthStore.getState();
    expect(token).toBe("my-token");
    expect(user).toEqual(demoUser);
  });

  it("logout でトークンとユーザーがクリアされる", () => {
    useAuthStore.setState({
      token: "some-token",
      user: { id: "u1", email: "x@x.com", name: "X", role: "MEMBER" },
    });
    useAuthStore.getState().logout();
    const { token, user } = useAuthStore.getState();
    expect(token).toBeNull();
    expect(user).toBeNull();
  });

  it("role が ADMIN の場合に正しく保持される", () => {
    const adminUser = {
      id: "admin-1",
      email: "admin@vnext.vn",
      name: "管理者 太郎",
      role: "ADMIN" as const,
    };
    useAuthStore.getState().setAuth("token-admin", adminUser);
    expect(useAuthStore.getState().user?.role).toBe("ADMIN");
  });

  it("role が PM の場合に正しく保持される", () => {
    const pmUser = {
      id: "pm-1",
      email: "pm@vnext.vn",
      name: "山田 PM",
      role: "PM" as const,
    };
    useAuthStore.getState().setAuth("token-pm", pmUser);
    expect(useAuthStore.getState().user?.role).toBe("PM");
  });
});
