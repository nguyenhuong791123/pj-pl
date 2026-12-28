"""ユーザー管理エンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_pm, create_member, create_department, auth_headers


pytestmark = pytest.mark.asyncio


class TestListUsers:
    async def test_admin_can_list(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/users", headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        assert "items" in body["data"]
        assert "total" in body["data"]

    async def test_pm_can_list(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.get("/api/users", headers=auth_headers(pm))
        assert resp.status_code == 200

    async def test_member_cannot_list(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/users", headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_unauthenticated_cannot_list(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/users")
        assert resp.status_code == 401

    async def test_pagination(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/users", headers=auth_headers(admin), params={"page": 1, "per_page": 5})
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["page"] == 1
        assert data["per_page"] == 5


class TestGetUser:
    async def test_admin_get_any_user(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        member = await create_member(db_session)
        resp = await client.get(f"/api/users/{member.id}", headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["data"]["id"] == member.id

    async def test_member_get_own_profile(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get(f"/api/users/{member.id}", headers=auth_headers(member))
        assert resp.status_code == 200

    async def test_member_cannot_get_other(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        admin = await create_admin(db_session)
        resp = await client.get(f"/api/users/{admin.id}", headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_get_nonexistent_user(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/users/nonexistent-id", headers=auth_headers(admin))
        assert resp.status_code == 404


class TestCreateUser:
    async def test_admin_can_create(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {
            "email": "new@example.com",
            "name": "新規ユーザー",
            "role": "MEMBER",
            "employee_type": "EMPLOYEE",
            "capacity_hours_per_day": 8.0,
            "is_active": True,
            "password": "NewUser1!",
        }
        resp = await client.post("/api/users", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        assert body["data"]["email"] == "new@example.com"

    async def test_pm_cannot_create(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        payload = {
            "email": "new2@example.com",
            "name": "新規",
            "role": "MEMBER",
            "employee_type": "EMPLOYEE",
            "capacity_hours_per_day": 8.0,
        }
        resp = await client.post("/api/users", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 403

    async def test_invalid_role_rejected(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {
            "email": "bad@example.com",
            "name": "バッド",
            "role": "SUPERADMIN",
            "employee_type": "EMPLOYEE",
            "capacity_hours_per_day": 8.0,
        }
        resp = await client.post("/api/users", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 422

    async def test_invalid_email_rejected(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {
            "email": "not-an-email",
            "name": "バッド",
            "role": "MEMBER",
            "employee_type": "EMPLOYEE",
            "capacity_hours_per_day": 8.0,
        }
        resp = await client.post("/api/users", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 422

    async def test_weak_password_rejected(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        payload = {
            "email": "weak@example.com",
            "name": "ウィーク",
            "role": "MEMBER",
            "employee_type": "EMPLOYEE",
            "capacity_hours_per_day": 8.0,
            "password": "password",
        }
        resp = await client.post("/api/users", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 422


class TestUpdateUser:
    async def test_admin_can_update(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        member = await create_member(db_session)
        payload = {"name": "更新後名前", "state_version": member.state_version}
        resp = await client.put(f"/api/users/{member.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "更新後名前"

    async def test_state_version_conflict(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        member = await create_member(db_session)
        payload = {"name": "変更", "state_version": 999}
        resp = await client.put(f"/api/users/{member.id}", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 409

    async def test_update_nonexistent(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.put("/api/users/nonexistent", json={"name": "x", "state_version": 1}, headers=auth_headers(admin))
        assert resp.status_code == 404


class TestDeleteUser:
    async def test_admin_can_delete(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        member = await create_member(db_session)
        resp = await client.delete(
            f"/api/users/{member.id}",
            headers=auth_headers(admin),
            params={"state_version": member.state_version},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["message"] == "無効化しました"

    async def test_cannot_delete_self(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.delete(
            f"/api/users/{admin.id}",
            headers=auth_headers(admin),
            params={"state_version": admin.state_version},
        )
        assert resp.status_code == 403
