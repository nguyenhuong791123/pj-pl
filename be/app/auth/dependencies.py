from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError
from app.auth.service import decode_token, get_user_by_id
from app.database import get_db
from app.models.user import User
from app.models.token_blacklist import TokenBlacklist
from app.core.exceptions import Unauthorized, PermissionDenied
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials:
        raise Unauthorized("認証トークンが必要です")

    raw_token = credentials.credentials

    try:
        payload = decode_token(raw_token)
        user_id: str = payload.get("sub")
        if not user_id:
            raise Unauthorized("無効なトークンです")
    except JWTError:
        raise Unauthorized("トークンの検証に失敗しました")

    # ブラックリスト確認: JWT の jti クレームで照合 (SEC-22, SEC-37)
    jti = payload.get("jti")
    if jti:
        bl_result = await db.execute(
            select(TokenBlacklist).where(TokenBlacklist.jti == jti)
        )
        if bl_result.scalar_one_or_none():
            raise Unauthorized("このトークンは無効化されています。再度ログインしてください")

    user = await get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise Unauthorized("ユーザーが見つかりません")
    return user


def require_role(*roles: str):
    async def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise PermissionDenied(f"この操作には {', '.join(roles)} 権限が必要です")
        return current_user
    return checker


require_admin = require_role("ADMIN")
require_admin_or_pm = require_role("ADMIN", "PM")
