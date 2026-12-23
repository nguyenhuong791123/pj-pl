from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError
from app.auth.service import decode_token, get_user_by_id
from app.database import get_db
from app.models.user import User
from app.core.exceptions import Unauthorized, PermissionDenied

bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials:
        raise Unauthorized("認証トークンが必要です")
    try:
        payload = decode_token(credentials.credentials)
        user_id: str = payload.get("sub")
        if not user_id:
            raise Unauthorized("無効なトークンです")
    except JWTError:
        raise Unauthorized("トークンの検証に失敗しました")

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