"""認証エンドポイントのテスト"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.conftest import create_admin, create_member, auth_headers
from app.auth.service import create_access_token, decode_token, hash_password, verify_password


pytestmark = pytest.mark.asyncio


# =========================================================
# サービス層ユニットテスト
# =========================================================

class TestPasswordService:
    def test_hash_and_verify(self):
        plain = "MySecret1!"
        hashed = hash_password(plain)
        assert hashed != plain
        assert verify_password(plain, hashed)

    def test_wrong_password_fails(self):
        hashed = hash_password("Correct1!")
        assert not verify_password("Wrong1!", hashed)

    def test_hash_is_unique(self):
        h1 = hash_password("Same1!")
        h2 = hash_password("Same1!")
        assert h1 != h2  # bcrypt はソルトが毎回異なる


class TestTokenService:
    def test_create_and_decode(self):
        token = create_access_token({"sub": "user-id-123", "role": "ADMIN"})
        payload = decode_token(token)
        assert payload["sub"] == "user-id-123"
        assert payload["role"] == "ADMIN"

    def test_expired_token_raises(self):
        from datetime import timedelta
        from jose import JWTError
        token = create_access_token({"sub": "x", "role": "MEMBER"}, expires_delta=timedelta(seconds=-1))
        with pytest.raises(JWTError):
            decode_token(token)

    def test_tampered_token_raises(self):
        from jose import JWTError
        token = create_access_token({"sub": "x", "role": "MEMBER"})
        tampered = token[:-4] + "xxxx"
        with pytest.raises(JWTError):
            decode_token(tampered)


# =========================================================
# API 統合テスト
# =========================================================

class TestLoginEndpoint:
    async def test_login_success(self, client: AsyncClient, db_session: AsyncSession):
        await create_admin(db_session)
        resp = await client.post("/api/auth/login", json={"email": "admin@test.com", "password": "Admin1234!"})
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        assert "access_token" in body["data"]
        assert body["data"]["token_type"] == "bearer"
        assert body["data"]["user"]["role"] == "ADMIN"

    async def test_login_wrong_password(self, client: AsyncClient, db_session: AsyncSession):
        await create_admin(db_session)
        resp = await client.post("/api/auth/login", json={"email": "admin@test.com", "password": "Wrong1234!"})
        assert resp.status_code == 401
        assert resp.json()["status"] == "error"

    async def test_login_nonexistent_user(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "Test1234!"})
        assert resp.status_code == 401

    async def test_login_invalid_email_format(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.post("/api/auth/login", json={"email": "not-an-email", "password": "Test1234!"})
        assert resp.status_code == 422

    async def test_login_empty_password(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.post("/api/auth/login", json={"email": "admin@test.com", "password": ""})
        assert resp.status_code == 422

    async def test_login_inactive_user(self, client: AsyncClient, db_session: AsyncSession):
        from tests.conftest import create_user
        await create_user(db_session, email="inactive@test.com", is_active=False)
        resp = await client.post("/api/auth/login", json={"email": "inactive@test.com", "password": "Test1234!"})
        assert resp.status_code == 401


class TestMeEndpoint:
    async def test_get_me_success(self, client: AsyncClient, db_session: AsyncSession):
        user = await create_admin(db_session)
        resp = await client.get("/api/auth/me", headers=auth_headers(user))
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["id"] == user.id
        assert body["data"]["email"] == user.email

    async def test_get_me_no_token(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/auth/me")
        assert resp.status_code == 401

    async def test_get_me_invalid_token(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401


class TestLogoutEndpoint:
    async def test_logout_success(self, client: AsyncClient, db_session: AsyncSession):
        user = await create_admin(db_session)
        resp = await client.post("/api/auth/logout", headers=auth_headers(user))
        assert resp.status_code == 200
        assert resp.json()["data"]["message"] == "ログアウトしました"

    async def test_logout_no_token(self, client: AsyncClient, db_session: AsyncSession):
        resp = await client.post("/api/auth/logout")
        assert resp.status_code == 401
