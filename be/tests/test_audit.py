"""監査ログエンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_pm, create_member, auth_headers


pytestmark = pytest.mark.asyncio


class TestAuditLogs:
    async def test_admin_can_list(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/audit-logs", headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        assert "items" in body["data"]

    async def test_pm_cannot_list(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.get("/api/audit-logs", headers=auth_headers(pm))
        assert resp.status_code == 403

    async def test_member_cannot_list(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/audit-logs", headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_unauthenticated_blocked(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/audit-logs")
        assert resp.status_code == 401

    async def test_pagination_params(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/audit-logs", headers=auth_headers(admin), params={"page": 1, "per_page": 5})
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["per_page"] == 5
