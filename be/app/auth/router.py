import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr, field_validator
from app.database import get_db
from app.auth.service import authenticate_user, create_access_token, decode_token
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.token_blacklist import TokenBlacklist
from app.core.envelope import ApiResponse
from app.core.exceptions import Unauthorized
from app.core.audit import record_audit
from app.core.rate_limit import login_rate_limiter
from jose import JWTError

router = APIRouter(prefix="/auth", tags=["認証"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("パスワードを入力してください")
        return v


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/login")
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    # レート制限チェック（IP ベース）
    client_ip = _get_client_ip(request)
    login_rate_limiter.check(client_ip)

    user = await authenticate_user(db, body.email, body.password)
    if not user:
        # 失敗回数をカウント
        login_rate_limiter.record_failure(client_ip)
        await record_audit(
            db, None, None, "LOGIN_FAILED", "users",
            ip_address=client_ip,
        )
        await db.commit()
        raise Unauthorized("メールアドレスまたはパスワードが違います")

    # 成功時は失敗カウントをリセット
    login_rate_limiter.reset(client_ip)

    token = create_access_token({"sub": user.id, "role": user.role})
    await record_audit(
        db, user.id, user.name, "LOGIN", "users", target_id=user.id,
        ip_address=client_ip,
        user_agent=request.headers.get("user-agent"),
    )
    await db.commit()
    return ApiResponse.success(
        data={
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "role": user.role,
                "avatar_url": user.avatar_url,
                "department_id": user.department_id,
            },
        },
        evidence={"id": user.id},
    )


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return ApiResponse.success(
        data={
            "id": current_user.id,
            "email": current_user.email,
            "name": current_user.name,
            "role": current_user.role,
            "avatar_url": current_user.avatar_url,
            "department_id": current_user.department_id,
            "employee_type": current_user.employee_type,
        },
        state_version=current_user.state_version,
    )


@router.post("/logout")
async def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # トークンをブラックリストに登録してサーバー側で無効化 (SEC-22)
    import datetime

    auth_header = request.headers.get("Authorization", "")
    raw_token = auth_header.removeprefix("Bearer ").strip() if auth_header.startswith("Bearer ") else ""

    if raw_token:
        try:
            payload = decode_token(raw_token)
            jti = payload.get("jti")
            exp_ts = payload.get("exp")
            expires_at = (
                datetime.datetime.fromtimestamp(exp_ts, tz=datetime.timezone.utc)
                if exp_ts
                else datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)
            )
        except JWTError:
            jti = None
            expires_at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)

        # jti クレームが存在する場合はそれをキーとして使用し、存在しない場合はトークン末尾64文字で代替
        jti_key = jti if jti else raw_token[-64:]

        # 既にブラックリストに存在しない場合のみ追加
        existing = await db.execute(
            select(TokenBlacklist).where(TokenBlacklist.jti == jti_key)
        )
        if not existing.scalar_one_or_none():
            bl = TokenBlacklist(
                id=str(uuid.uuid4()),
                jti=jti_key,
                expires_at=expires_at,
            )
            db.add(bl)

    await record_audit(db, current_user.id, current_user.name, "LOGOUT", "users", target_id=current_user.id)
    await db.commit()
    return ApiResponse.success(data={"message": "ログアウトしました"})


def _get_client_ip(request: Request) -> str:
    """信頼するプロキシからの X-Forwarded-For を使って実 IP を取得する"""
    # nginx が設定した X-Real-IP を優先（プロキシ構成では信頼できる）
    x_real_ip = request.headers.get("X-Real-IP")
    if x_real_ip:
        return x_real_ip.strip()
    # X-Forwarded-For の最初のエントリ（nginx が付与した場合）
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
