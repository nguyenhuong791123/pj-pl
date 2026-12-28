"""アサイン・工数ログエンドポイントのテスト"""
import uuid
import pytest
from datetime import date, timedelta
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import (
    create_admin, create_pm, create_member,
    create_client, create_project, auth_headers,
)
from app.models.assignment import Assignment


pytestmark = pytest.mark.asyncio


async def _make_assignment(
    db: AsyncSession,
    user_id: str,
    project_id: str,
    status: str = "DRAFT",
    allocation_pct: float = 100.0,
) -> Assignment:
    today = date.today()
    a = Assignment(
        id=str(uuid.uuid4()),
        user_id=user_id,
        project_id=project_id,
        start_date=today,
        end_date=today + timedelta(days=30),
        allocation_pct=allocation_pct,
        status=status,
        is_simulated=False,
        state_version=1,
    )
    db.add(a)
    await db.commit()
    await db.refresh(a)
    return a


class TestListAssignments:
    async def test_admin_list(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        resp = await client.get("/api/assignments", headers=auth_headers(admin))
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"

    async def test_member_sees_only_own(self, client: AsyncClient, db_session: AsyncSession):
        """MEMBER ロールは自分のアサインのみ参照できる"""
        member = await create_member(db_session)
        pm = await create_pm(db_session)
        cl = await create_client(db_session, code="ACL01")
        proj = await create_project(db_session, client_id=cl.id, code="APJ01")
        await _make_assignment(db_session, member.id, proj.id)
        resp = await client.get("/api/assignments", headers=auth_headers(member))
        assert resp.status_code == 200
        items = resp.json()["data"]["items"]
        assert all(item["user_id"] == member.id for item in items)

    async def test_unauthenticated_blocked(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/assignments")
        assert resp.status_code == 401


class TestCreateAssignment:
    async def test_pm_can_create(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="ACL02")
        proj = await create_project(db_session, client_id=cl.id, code="APJ02")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "start_date": today.isoformat(),
            "end_date": (today + timedelta(days=30)).isoformat(),
            "allocation_pct": 100.0,
        }
        resp = await client.post("/api/assignments", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["status"] == "DRAFT"
        assert body["evidence"]["id"] is not None

    async def test_member_cannot_create(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        cl = await create_client(db_session, code="ACL03")
        proj = await create_project(db_session, client_id=cl.id, code="APJ03")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "start_date": today.isoformat(),
            "end_date": (today + timedelta(days=10)).isoformat(),
            "allocation_pct": 50.0,
        }
        resp = await client.post("/api/assignments", json=payload, headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_invalid_allocation_pct(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="ACL04")
        proj = await create_project(db_session, client_id=cl.id, code="APJ04")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "start_date": today.isoformat(),
            "end_date": (today + timedelta(days=10)).isoformat(),
            "allocation_pct": 300.0,
        }
        resp = await client.post("/api/assignments", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 422

    async def test_end_before_start_rejected(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="ACL05")
        proj = await create_project(db_session, client_id=cl.id, code="APJ05")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "start_date": today.isoformat(),
            "end_date": (today - timedelta(days=1)).isoformat(),
            "allocation_pct": 100.0,
        }
        resp = await client.post("/api/assignments", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 422

    async def test_idempotency_key_dedup(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="ACL06")
        proj = await create_project(db_session, client_id=cl.id, code="APJ06")
        today = date.today()
        key = f"idem-{uuid.uuid4()}"
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "start_date": today.isoformat(),
            "end_date": (today + timedelta(days=10)).isoformat(),
            "allocation_pct": 100.0,
            "idempotency_key": key,
        }
        resp1 = await client.post("/api/assignments", json=payload, headers=auth_headers(pm))
        assert resp1.status_code == 200
        resp2 = await client.post("/api/assignments", json=payload, headers=auth_headers(pm))
        # 重複リクエストは HTTP 200 + error ステータスで返す
        assert resp2.status_code == 200
        assert resp2.json()["status"] == "error"
        assert resp2.json()["error"]["code"] == "DUPLICATE_REQUEST"


class TestUpdateAssignment:
    async def test_pm_can_update(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="UPL01")
        proj = await create_project(db_session, client_id=cl.id, code="UPJ01")
        assign = await _make_assignment(db_session, member.id, proj.id)
        today = date.today()
        payload = {
            "note": "更新済みメモ",
            "state_version": assign.state_version,
        }
        resp = await client.put(f"/api/assignments/{assign.id}", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 200
        assert resp.json()["data"]["note"] == "更新済みメモ"

    async def test_state_version_conflict(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="UPL02")
        proj = await create_project(db_session, client_id=cl.id, code="UPJ02")
        assign = await _make_assignment(db_session, member.id, proj.id)
        payload = {"note": "x", "state_version": 999}
        resp = await client.put(f"/api/assignments/{assign.id}", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 409


class TestAssignmentStatus:
    async def test_draft_to_pending(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="STL01")
        proj = await create_project(db_session, client_id=cl.id, code="STJ01")
        assign = await _make_assignment(db_session, member.id, proj.id, status="DRAFT")
        payload = {"status": "PENDING", "state_version": assign.state_version}
        resp = await client.post(f"/api/assignments/{assign.id}/status", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 200
        assert resp.json()["data"]["status"] == "PENDING"

    async def test_pending_to_approved_requires_admin(self, client: AsyncClient, db_session: AsyncSession):
        admin = await create_admin(db_session)
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="STL02")
        proj = await create_project(db_session, client_id=cl.id, code="STJ02")
        assign = await _make_assignment(db_session, member.id, proj.id, status="PENDING")
        # PM は承認不可
        resp = await client.post(
            f"/api/assignments/{assign.id}/status",
            json={"status": "APPROVED", "state_version": assign.state_version},
            headers=auth_headers(pm),
        )
        assert resp.status_code == 403
        # ADMIN は承認可
        resp2 = await client.post(
            f"/api/assignments/{assign.id}/status",
            json={"status": "APPROVED", "state_version": assign.state_version},
            headers=auth_headers(admin),
        )
        assert resp2.status_code == 200
        assert resp2.json()["data"]["status"] == "APPROVED"

    async def test_invalid_transition(self, client: AsyncClient, db_session: AsyncSession):
        """DRAFT → APPROVED は不正な遷移"""
        admin = await create_admin(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="STL03")
        proj = await create_project(db_session, client_id=cl.id, code="STJ03")
        assign = await _make_assignment(db_session, member.id, proj.id, status="DRAFT")
        payload = {"status": "APPROVED", "state_version": assign.state_version}
        resp = await client.post(f"/api/assignments/{assign.id}/status", json=payload, headers=auth_headers(admin))
        assert resp.status_code == 422

    async def test_invalid_status_value(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        member = await create_member(db_session)
        cl = await create_client(db_session, code="STL04")
        proj = await create_project(db_session, client_id=cl.id, code="STJ04")
        assign = await _make_assignment(db_session, member.id, proj.id)
        payload = {"status": "UNKNOWN_STATUS", "state_version": assign.state_version}
        resp = await client.post(f"/api/assignments/{assign.id}/status", json=payload, headers=auth_headers(pm))
        assert resp.status_code == 422

    async def test_nonexistent_assignment(self, client: AsyncClient, db_session: AsyncSession):
        pm = await create_pm(db_session)
        resp = await client.post(
            "/api/assignments/nonexistent/status",
            json={"status": "PENDING", "state_version": 1},
            headers=auth_headers(pm),
        )
        assert resp.status_code == 404


class TestWorkLogs:
    async def test_create_work_log(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        cl = await create_client(db_session, code="WCL01")
        proj = await create_project(db_session, client_id=cl.id, code="WPJ01")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "work_date": today.isoformat(),
            "hours": 8.0,
            "description": "テスト作業",
        }
        resp = await client.post("/api/work-logs", json=payload, headers=auth_headers(member))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["hours"] == 8.0
        assert body["evidence"]["id"] is not None

    async def test_member_cannot_create_for_other(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        admin = await create_admin(db_session)
        cl = await create_client(db_session, code="WCL02")
        proj = await create_project(db_session, client_id=cl.id, code="WPJ02")
        today = date.today()
        payload = {
            "user_id": admin.id,
            "project_id": proj.id,
            "work_date": today.isoformat(),
            "hours": 8.0,
        }
        resp = await client.post("/api/work-logs", json=payload, headers=auth_headers(member))
        assert resp.status_code == 403

    async def test_invalid_hours_zero(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        cl = await create_client(db_session, code="WCL03")
        proj = await create_project(db_session, client_id=cl.id, code="WPJ03")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "work_date": today.isoformat(),
            "hours": 0.0,
        }
        resp = await client.post("/api/work-logs", json=payload, headers=auth_headers(member))
        assert resp.status_code == 422

    async def test_invalid_hours_over_24(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        cl = await create_client(db_session, code="WCL04")
        proj = await create_project(db_session, client_id=cl.id, code="WPJ04")
        today = date.today()
        payload = {
            "user_id": member.id,
            "project_id": proj.id,
            "work_date": today.isoformat(),
            "hours": 25.0,
        }
        resp = await client.post("/api/work-logs", json=payload, headers=auth_headers(member))
        assert resp.status_code == 422

    async def test_list_work_logs(self, client: AsyncClient, db_session: AsyncSession):
        member = await create_member(db_session)
        resp = await client.get("/api/work-logs", headers=auth_headers(member))
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"
