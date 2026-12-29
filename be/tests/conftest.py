"""
テスト共通フィクスチャ

- SQLite in-memory で DB を構築（PostgreSQL 不要）
- app の get_db / get_settings 依存をオーバーライド
- DEBUG=true にして SECRET_KEY チェックをスキップ
"""
import os
import pytest
import pytest_asyncio
from typing import AsyncGenerator

# テスト用環境変数を最初に設定（app のインポート前）
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("SECRET_KEY", "test_secret_key_for_pytest_32chars_minimum")
os.environ.setdefault("DB_PASSWORD", "test-db-password")
os.environ.setdefault("DB_HOST", "localhost")

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool
from httpx import AsyncClient, ASGITransport

from app.models.base import Base
# 全モデルを登録するためインポート
from app.models import user, project, assignment, audit, token_blacklist  # noqa: F401
from app.database import get_db
from app.config import get_settings, Settings
from app.auth.service import hash_password, create_access_token
from app.models.user import User, Department, Skill
from app.models.project import Client, Project


# --- SQLite in-memory エンジン ---
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_tables():
    """セッション開始時にテーブルを作成し、終了時に破棄する"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """各テスト用のトランザクション付き DB セッション（テスト後にロールバック）"""
    async with test_engine.connect() as conn:
        await conn.begin()
        async with AsyncSession(conn, expire_on_commit=False) as session:
            yield session
        await conn.rollback()


def _get_test_settings() -> Settings:
    return Settings(
        debug=True,
        secret_key="test_secret_key_for_pytest_32chars_minimum",
        db_host="localhost",
        db_name=":memory:",
    )


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """テスト用 ASGI クライアント。DB セッションをオーバーライド済み"""
    from app.main import app

    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_settings] = _get_test_settings

    # サブアプリ (api) にも同じオーバーライドを適用
    from app.main import api
    api.dependency_overrides[get_db] = _override_get_db
    api.dependency_overrides[get_settings] = _get_test_settings

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
    api.dependency_overrides.clear()


# --- テスト用データ作成ヘルパー ---

async def create_user(
    db: AsyncSession,
    email: str = "test@example.com",
    name: str = "テストユーザー",
    role: str = "MEMBER",
    password: str = "Test1234!",
    is_active: bool = True,
) -> User:
    import uuid
    u = User(
        id=str(uuid.uuid4()),
        email=email,
        name=name,
        role=role,
        employee_type="EMPLOYEE",
        capacity_hours_per_day=8.0,
        is_active=is_active,
        password_hash=hash_password(password),
        state_version=1,
    )
    db.add(u)
    await db.commit()
    await db.refresh(u)
    return u


async def create_admin(db: AsyncSession) -> User:
    return await create_user(db, email="admin@test.com", name="管理者", role="ADMIN", password="Admin1234!")


async def create_pm(db: AsyncSession) -> User:
    return await create_user(db, email="pm@test.com", name="PM ユーザー", role="PM", password="Pm123456!")


async def create_member(db: AsyncSession) -> User:
    return await create_user(db, email="member@test.com", name="メンバー", role="MEMBER", password="Member123!")


def auth_headers(user: User) -> dict:
    """Bearer トークン付きヘッダを生成"""
    token = create_access_token({"sub": user.id, "role": user.role})
    return {"Authorization": f"Bearer {token}"}


async def create_department(db: AsyncSession, name: str = "開発部", code: str = "DEV") -> Department:
    import uuid
    d = Department(id=str(uuid.uuid4()), name=name, code=code, state_version=1)
    db.add(d)
    await db.commit()
    await db.refresh(d)
    return d


async def create_client(db: AsyncSession, name: str = "テスト顧客", code: str = "TC01") -> Client:
    import uuid
    c = Client(
        id=str(uuid.uuid4()),
        name=name,
        code=code,
        is_active=True,
        state_version=1,
    )
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return c


async def create_project(
    db: AsyncSession,
    client_id: str,
    name: str = "テストプロジェクト",
    code: str = "TP001",
    status: str = "ACTIVE",
) -> Project:
    import uuid
    p = Project(
        id=str(uuid.uuid4()),
        name=name,
        code=code,
        client_id=client_id,
        status=status,
        color="#6366f1",
        state_version=1,
    )
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return p
