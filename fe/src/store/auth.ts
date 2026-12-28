import { create } from "zustand";
import { persist } from "zustand/middleware";

export interface AuthUser {
  id: string;
  email: string;
  name: string;
  role: "ADMIN" | "PM" | "MEMBER";
  avatar_url?: string;
  department_id?: string;
}

interface AuthState {
  token: string | null;
  user: AuthUser | null;
  setAuth: (token: string, user: AuthUser) => void;
  logout: () => void;
}

// JWT トークンを sessionStorage に保存することでブラウザタブを閉じると自動ログアウトし、
// タブをまたいだトークン共有も防止する。
// XSS リスクは CSP ヘッダ（nginx 設定済み）および Content-Type の厳格化で軽減する。
// ログアウト時はサーバー側ブラックリスト（JWTブラックリスト方式）で即座に無効化される。
export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      setAuth: (token, user) => set({ token, user }),
      logout: () => set({ token: null, user: null }),
    }),
    {
      name: "auth-storage",
      // sessionStorage を使用することで:
      // 1. タブを閉じると自動ログアウト（無操作タイムアウトの補完）
      // 2. タブ間でのトークン共有を防止
      // 3. localStorage よりも攻撃面を縮小
      storage: {
        getItem: (key) => {
          const val = sessionStorage.getItem(key);
          return val ? JSON.parse(val) : null;
        },
        setItem: (key, value) => {
          sessionStorage.setItem(key, JSON.stringify(value));
        },
        removeItem: (key) => {
          sessionStorage.removeItem(key);
        },
      },
    }
  )
);
