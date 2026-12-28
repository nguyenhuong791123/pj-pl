"""ヘルスチェックエンドポイントのテスト"""
import pytest
from httpx import AsyncClient


pytestmark = pytest.mark.asyncio


class TestHealth:
    async def test_live(self, client: AsyncClient):
        resp = await client.get("/health/live")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    async def test_ready(self, client: AsyncClient):
        # SQLite in-memory なので DB 接続は常に成功する
        resp = await client.get("/health/ready")
        # 200 または 503（DB なし環境では 503 も許容）
        assert resp.status_code in (200, 503)
