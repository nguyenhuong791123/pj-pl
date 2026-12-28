"""レート制限・ロックアウトのユニットテスト"""
import time
import pytest

from app.core.rate_limit import LoginRateLimiter
from app.core.exceptions import Unauthorized


class TestLoginRateLimiter:
    def test_no_lockout_initially(self):
        limiter = LoginRateLimiter()
        # 例外が発生しないことを確認
        limiter.check("1.2.3.4")

    def test_lockout_after_max_failures(self):
        limiter = LoginRateLimiter()
        ip = "10.0.0.1"
        for _ in range(10):
            limiter.record_failure(ip)
        with pytest.raises(Unauthorized):
            limiter.check(ip)

    def test_reset_clears_failures(self):
        limiter = LoginRateLimiter()
        ip = "10.0.0.2"
        for _ in range(5):
            limiter.record_failure(ip)
        limiter.reset(ip)
        # リセット後はロックされない
        limiter.check(ip)

    def test_different_ips_independent(self):
        limiter = LoginRateLimiter()
        for _ in range(10):
            limiter.record_failure("10.0.0.3")
        # 別 IP は影響を受けない
        limiter.check("10.0.0.4")

    def test_failure_count_increments(self):
        limiter = LoginRateLimiter()
        ip = "10.0.0.5"
        for i in range(9):
            limiter.record_failure(ip)
        # 9 回ではまだロックされない
        limiter.check(ip)
        # 10 回目でロック
        limiter.record_failure(ip)
        with pytest.raises(Unauthorized):
            limiter.check(ip)
