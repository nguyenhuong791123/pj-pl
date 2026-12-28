"""
ログイン試行のレート制限・一時ロックアウト（インメモリ実装）

- 10回連続失敗で5分間ロックアウト（デモアカウントが永久にロックされないよう設計）
- ロックアウト期間が過ぎれば自動解除
- プロセス再起動でリセットされる（デモ用途に適切）
"""
import time
import threading
from app.core.exceptions import Unauthorized

# ロックアウト設定
_MAX_FAILURES = 10          # 失敗許容回数
_LOCKOUT_SECONDS = 300      # ロックアウト期間（5分）
_WINDOW_SECONDS = 600       # 失敗カウントのウィンドウ（10分）


class LoginRateLimiter:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        # {ip: {"failures": int, "first_failure_at": float, "locked_until": float}}
        self._state: dict[str, dict] = {}

    def check(self, ip: str) -> None:
        """ロックアウト中なら Unauthorized を送出する"""
        with self._lock:
            state = self._state.get(ip)
            if state is None:
                return
            now = time.time()
            locked_until = state.get("locked_until", 0.0)
            if locked_until > now:
                remaining = int(locked_until - now)
                raise Unauthorized(
                    f"ログイン試行が多すぎます。{remaining}秒後に再試行してください"
                )
            # ウィンドウ期間を過ぎていればリセット
            first = state.get("first_failure_at", 0.0)
            if now - first > _WINDOW_SECONDS:
                del self._state[ip]

    def record_failure(self, ip: str) -> None:
        """ログイン失敗を記録し、閾値を超えたらロックアウトする"""
        with self._lock:
            now = time.time()
            state = self._state.get(ip)
            if state is None:
                self._state[ip] = {
                    "failures": 1,
                    "first_failure_at": now,
                    "locked_until": 0.0,
                }
                return
            # ウィンドウ期間を過ぎていればリセット
            if now - state.get("first_failure_at", 0.0) > _WINDOW_SECONDS:
                self._state[ip] = {
                    "failures": 1,
                    "first_failure_at": now,
                    "locked_until": 0.0,
                }
                return
            state["failures"] += 1
            if state["failures"] >= _MAX_FAILURES:
                state["locked_until"] = now + _LOCKOUT_SECONDS

    def reset(self, ip: str) -> None:
        """ログイン成功時に失敗カウントをリセットする"""
        with self._lock:
            self._state.pop(ip, None)


# シングルトンインスタンス
login_rate_limiter = LoginRateLimiter()
