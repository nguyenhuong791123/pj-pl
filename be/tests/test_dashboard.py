"""ダッシュボードエンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_pm, create_member, auth_headers


pytestmark = pytest.mark.asyncio


class TestDashboard:
    async def test_admin_can_access(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/dashboard", headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        kpi = body["data"]["kpi"]
        assert "total_members" in kpi
        assert "active_projects" in kpi
        assert "pending_assignments" in kpi
        assert "overloaded_members" in kpi
        assert "monthly_data" in body["data"]
        assert "alerts" in body["data"]

    async def test_pm_can_access(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.get("/api/dashboard", headers=auth_headers(pm))
        assert resp.status_code == 200

    async def test_member_can_access(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/dashboard", headers=auth_headers(member))
        assert resp.status_code == 200

    async def test_unauthenticated_blocked(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/dashboard")
        assert resp.status_code == 401
