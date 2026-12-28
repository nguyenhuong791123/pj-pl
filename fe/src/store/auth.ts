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

// セキュリティ上の注意:
// JWT トークンを localStorage に保存することは XSS 攻撃によるトークン窃取リスクがあります。
// 理想的には HttpOnly Cookie を使用すべきですが、このデモ環境では nginx が同一オリジンで
// API を転送しており、CSP ヘッダによって XSS リスクを軽減しています。
// 本番環境では HttpOnly Cookie + CSRF トークン方式への移行を推奨します。
//
// 無操作タイムアウト: ACCESS_TOKEN_EXPIRE_MINUTES (既定 480 分) でサーバー側トークンが期限切れになります。
// ブラックリスト方式によりログアウト後はトークンが即座に無効化されます。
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
      // ユーザー情報のみ永続化し、トークンは sessionStorage に近い扱いにすることも検討できます。
      // 現状は利便性のため localStorage に保存します。
    }
  )
);
