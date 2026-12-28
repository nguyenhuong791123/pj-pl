"""プロジェクト・顧客エンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_pm, create_member, create_client, create_project, auth_headers


pytestmark = pytest.mark.asyncio


class TestClients:
    async def test_admin_list_clients(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/clients", headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"

    async def test_pm_list_clients(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.get("/api/clients", headers=auth_headers(pm))
        assert resp.status_code == 200

    async def test_member_cannot_list_clients(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/clients", headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_admin_create_client(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {"name": "新顧客", "code": "NC01", "is_active": True}
        resp = await client.post("/api/clients", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["name"] == "新顧客"
        assert body["evidence"]["id"] is not None

    async def test_pm_cannot_create_client(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        payload = {"name": "顧客", "code": "X001"}
        resp = await client.post("/api/clients", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 403

    async def test_update_client(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, name="旧顧客", code="OLD01")
        payload = {"name": "新顧客名", "state_version": cl.state_version}
        resp = await client.put(f"/api/clients/{cl.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "新顧客名"

    async def test_update_client_state_version_conflict(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, name="顧客", code="CON01")
        payload = {"name": "x", "state_version": 999}
        resp = await client.put(f"/api/clients/{cl.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 409

    async def test_update_nonexistent_client(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.put("/api/clients/nonexistent", json={"name": "x", "state_version": 1}, headers=auth_headers(admin))
        assert resp.status_code == 404


class TestProjects:
    async def test_admin_list_projects(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/projects", headers=auth_headers(admin))
        assert resp.status_code == 200

    async def test_member_cannot_list_projects(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/projects", headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_admin_create_project(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC01")
        payload = {
            "name": "新プロジェクト",
            "code": "NP001",
            "client_id": cl.id,
            "status": "ACTIVE",
            "color": "#6366f1",
        }
        resp = await client.post("/api/projects", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["name"] == "新プロジェクト"

    async def test_invalid_status_rejected(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC02")
        payload = {
            "name": "プロジェクト",
            "code": "PJ002",
            "client_id": cl.id,
            "status": "INVALID_STATUS",
        }
        resp = await client.post("/api/projects", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 422

    async def test_negative_contract_amount_rejected(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC03")
        payload = {
            "name": "プロジェクト",
            "code": "PJ003",
            "client_id": cl.id,
            "status": "ACTIVE",
            "contract_amount": -1000,
        }
        resp = await client.post("/api/projects", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 422

    async def test_get_project(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC04")
        proj = await create_project(db_session, client_id=cl.id, code="GP001")
        resp = await client.get(f"/api/projects/{proj.id}", headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["data"]["id"] == proj.id

    async def test_get_nonexistent_project(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/projects/nonexistent", headers=auth_headers(admin))
        assert resp.status_code == 404

    async def test_update_project(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC05")
        proj = await create_project(db_session, client_id=cl.id, code="UP001")
        payload = {"name": "更新プロジェクト", "state_version": proj.state_version}
        resp = await client.put(f"/api/projects/{proj.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "更新プロジェクト"

    async def test_update_state_version_conflict(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC06")
        proj = await create_project(db_session, client_id=cl.id, code="UP002")
        payload = {"name": "x", "state_version": 999}
        resp = await client.put(f"/api/projects/{proj.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 409

    async def test_keyword_filter(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="PJC07")
        await create_project(db_session, client_id=cl.id, name="特別プロジェクト", code="SP001")
        resp = await client.get("/api/projects", headers=auth_headers(admin), params={"keyword": "特別"})
        assert resp.status_code == 200
        items = resp.json()["data"]["items"]
        assert any("特別" in p["name"] for p in items)
