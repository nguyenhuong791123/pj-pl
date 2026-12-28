"""レポートエンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_pm, create_member, auth_headers


pytestmark = pytest.mark.asyncio


class TestReports:
    async def test_admin_can_access(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/reports/gross-profit", headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        data = body["data"]
        assert "year" in data
        assert "month" in data
        assert "items" in data
        assert "summary" in data

    async def test_pm_cannot_access(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.get("/api/reports/gross-profit", headers=auth_headers(pm))
        assert resp.status_code == 403

    async def test_member_cannot_access(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/reports/gross-profit", headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_year_month_params(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get(
            "/api/reports/gross-profit",
            headers=auth_headers(admin),
            params={"year": 2025, "month": 3},
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["year"] == 2025
        assert data["month"] == 3
