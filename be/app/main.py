import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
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
    # DEBUG=False の時は OpenAPI ドキュメントを無効化
    openapi_url="/openapi.json" if settings.debug else None,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# 許可オリジンを環境変数ベースで構築
_allowed_origins: list[str] = [settings.frontend_url]
if "localhost" in settings.frontend_url or "127.0.0.1" in settings.frontend_url:
    # ローカル開発時は標準的なポートを追加
    _allowed_origins += [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)

# リクエストボディサイズ上限ミドルウェア（10MB）
@app.middleware("http")
async def limit_body_size_middleware(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > 10 * 1024 * 1024:
        return JSONResponse(
            status_code=413,
            content={"status": "error", "error": {"code": "REQUEST_TOO_LARGE", "message": "リクエストボディが大きすぎます（上限 10MB）"}},
        )
    return await call_next(request)

# BE 直接アクセス時の CSP ヘッダを含むセキュリティヘッダミドルウェア
@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    # バージョン情報を隠す (SEC-05)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    # BE 直接アクセス時の CSP（nginx 経由の場合は nginx の CSP が優先される）
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; "
        "frame-ancestors 'none';"
    )
    # uvicorn が付与する Server ヘッダを削除してバージョン情報を隠蔽 (SEC-05)
    # MutableHeaders は pop() を持たないため del で削除する
    if "server" in response.headers:
        del response.headers["server"]
    if "Server" in response.headers:
        del response.headers["Server"]
    # 認証が必要なエンドポイントのキャッシュ禁止 (SEC-15)
    if request.url.path.startswith("/api/") and request.url.path not in ("/api/health/live", "/api/health/ready"):
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
    return response


def _register_exception_handlers(target: FastAPI) -> None:
    """外側 app とサブアプリ api の両方に例外ハンドラーを登録する"""
    target.add_exception_handler(StateVersionMismatch, state_version_mismatch_handler)
    target.add_exception_handler(DuplicateIdempotencyKey, duplicate_idempotency_handler)
    target.add_exception_handler(PermissionDenied, permission_denied_handler)
    target.add_exception_handler(NotFound, not_found_handler)
    target.add_exception_handler(Unauthorized, unauthorized_handler)
    target.add_exception_handler(RuntimeError, rust_error_handler)
    target.add_exception_handler(ValueError, value_error_handler)


# 外側アプリに例外ハンドラーを登録
_register_exception_handlers(app)

# ルーター登録
app.include_router(health_router)

api = FastAPI(
    title="API v1",
    openapi_url="/openapi.json" if settings.debug else None,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# サブアプリにも同じ例外ハンドラーを登録（SEC-03 対応）
_register_exception_handlers(api)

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
