import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.core.exceptions import (
    StateVersionMismatch, DuplicateIdempotencyKey,
    PermissionDenied, NotFound, Unauthorized,
    state_version_mismatch_handler, duplicate_idempotency_handler,
    permission_denied_handler, not_found_handler, unauthorized_handler,
    rust_error_handler, value_error_handler,
)
from app.routers.health import router as health_router
from app.routers.dashboard import router as dashboard_router
from app.routers.users import router as users_router
from app.routers.skills import router as skills_router
from app.routers.departments import router as departments_router
from app.routers.projects import clients_router, projects_router
from app.routers.assignments import assignments_router, worklogs_router
from app.routers.resources import router as resources_router
from app.routers.audit import router as audit_router
from app.routers.notifications import router as notifications_router
from app.routers.reports import router as reports_router
from app.auth.router import router as auth_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 起動時にデモデータ投入
    from app.seed.seed import run_seed
    try:
        await run_seed()
    except Exception as e:
        print(f"シード実行エラー (続行します): {e}")
    yield


app = FastAPI(
    title="リソース管理システム API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 例外ハンドラー
app.add_exception_handler(StateVersionMismatch, state_version_mismatch_handler)
app.add_exception_handler(DuplicateIdempotencyKey, duplicate_idempotency_handler)
app.add_exception_handler(PermissionDenied, permission_denied_handler)
app.add_exception_handler(NotFound, not_found_handler)
app.add_exception_handler(Unauthorized, unauthorized_handler)
app.add_exception_handler(RuntimeError, rust_error_handler)
app.add_exception_handler(ValueError, value_error_handler)

# ルーター登録
app.include_router(health_router)

api = FastAPI(title="API v1")
api.include_router(auth_router)
api.include_router(dashboard_router)
api.include_router(users_router)
api.include_router(skills_router)
api.include_router(departments_router)
api.include_router(clients_router)
api.include_router(projects_router)
api.include_router(assignments_router)
api.include_router(worklogs_router)
api.include_router(resources_router)
api.include_router(audit_router)
api.include_router(notifications_router)
api.include_router(reports_router)

app.mount("/api", api)