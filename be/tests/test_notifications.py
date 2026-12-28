"""通知エンドポイントのテスト"""
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_member, auth_headers
from app.models.audit import Notification


pytestmark = pytest.mark.asyncio


async def _create_notification(
    db: AsyncSession,
    user_id: str,
    title: str = "テスト通知",
    is_read: bool = False,
) -> Notification:
    n = Notification(
        id=str(uuid.uuid4()),
        user_id=user_id,
        title=title,
        message="テストメッセージ",
        category="INFO",
        is_read=is_read,
    )
    db.add(n)
    await db.commit()
    await db.refresh(n)
    return n


class TestListNotifications:
    async def test_list_own_notifications(self, client: AsyncClient, db_session: AsyncSession):
        user = await create_member(db_session)
        await _create_notification(db_session, user.id, title="通知A")
        await _create_notification(db_session, user.id, title="通知B", is_read=True)
        resp = await client.get("/api/notifications", headers=auth_headers(user))
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        assert body["data"]["total"] >= 2
        assert "unread_count" in body["data"]

    async def test_unread_only_filter(self, client: AsyncClient, db_session: AsyncSession):
        user = await create_member(db_session)
        await _create_notification(db_session, user.id, is_read=False)
        await _create_notification(db_session, user.id, is_read=True)
        resp = await client.get("/api/notifications", headers=auth_headers(user), params={"unread_only": True})
        assert resp.status_code == 200
        items = resp.json()["data"]["items"]
        assert all(not n["is_read"] for n in items)

    async def test_unauthenticated_blocked(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/notifications")
        assert resp.status_code == 401


class TestMarkRead:
    async def test_mark_single_read(self, client: AsyncClient, db_session: AsyncSession):
        user = await create_member(db_session)
        notif = await _create_notification(db_session, user.id, is_read=False)
        resp = await client.post(f"/api/notifications/{notif.id}/read", headers=auth_headers(user))
        assert resp.status_code == 200
        assert resp.json()["data"]["message"] == "既読にしました"

    async def test_mark_all_read(self, client: AsyncClient, db_session: AsyncSession):
        user = await create_member(db_session)
        await _create_notification(db_session, user.id, is_read=False)
        await _create_notification(db_session, user.id, is_read=False)
        resp = await client.post("/api/notifications/read-all", headers=auth_headers(user))
        assert resp.status_code == 200
        assert resp.json()["data"]["message"] == "すべて既読にしました"

        # 既読確認
        resp2 = await client.get("/api/notifications", headers=auth_headers(user))
        assert resp2.json()["data"]["unread_count"] == 0
