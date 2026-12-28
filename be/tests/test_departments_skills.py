"""部署・スキルエンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_pm, create_member, create_department, auth_headers


pytestmark = pytest.mark.asyncio


class TestDepartments:
    async def test_all_roles_can_list(self, client: AsyncClient, db_session: AsyncSession):
        for creator in [create_admin, create_pm, create_member]:
            user = await creator(db_session)
            resp = await client.get("/api/departments", headers=auth_headers(user))
            assert resp.status_code == 200

    async def test_admin_create(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {"name": "新部署", "code": "ND01"}
        resp = await client.post("/api/departments", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["name"] == "新部署"
        assert body["evidence"]["id"] is not None

    async def test_pm_cannot_create(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.post("/api/departments", json={"name": "x", "code": "X01"}, headers=auth_headers(pm))
        assert resp.status_code == 403

    async def test_update_department(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        dept = await create_department(db_session, name="旧部署", code="OLD01")
        payload = {"name": "新部署名", "state_version": dept.state_version}
        resp = await client.put(f"/api/departments/{dept.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "新部署名"

    async def test_update_state_version_conflict(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        dept = await create_department(db_session, name="部署", code="DPT01")
        payload = {"name": "x", "state_version": 999}
        resp = await client.put(f"/api/departments/{dept.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 409

    async def test_update_nonexistent(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.put(
            "/api/departments/nonexistent",
            json={"name": "x", "state_version": 1},
            headers=auth_headers(admin),
        )
        assert resp.status_code == 404


class TestSkills:
    async def test_all_roles_can_list(self, client: AsyncClient, db_session: AsyncSession):
        for creator in [create_admin, create_pm, create_member]:
            user = await creator(db_session)
            resp = await client.get("/api/skills", headers=auth_headers(user))
            assert resp.status_code == 200
            assert resp.json()["status"] == "success"

    async def test_admin_create_skill(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {"name": "Django", "category": "バックエンド"}
        resp = await client.post("/api/skills", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["name"] == "Django"
        assert body["evidence"]["id"] is not None

    async def test_pm_cannot_create_skill(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.post("/api/skills", json={"name": "Vue.js", "category": "フロントエンド"}, headers=auth_headers(pm))
        assert resp.status_code == 403

    async def test_member_cannot_create_skill(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.post("/api/skills", json={"name": "React", "category": "フロントエンド"}, headers=auth_headers(member))
        assert resp.status_code == 403
