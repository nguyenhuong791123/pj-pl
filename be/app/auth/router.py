import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from app.database import get_db
from app.auth.service import authenticate_user, create_access_token, decode_token
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.core.envelope import ApiResponse
from app.core.exceptions import Unauthorized
from app.core.audit import record_audit

router = APIRouter(prefix="/auth", tags=["認証"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/login")
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(db, body.email, body.password)
    if not user:
        await record_audit(
            db, None, None, "LOGIN_FAILED", "users",
            ip_address=request.client.host if request.client else None,
        )
        await db.commit()
        raise Unauthorized("メールアドレスまたはパスワードが違います")

    token = create_access_token({"sub": user.id, "role": user.role})
    await record_audit(
        db, user.id, user.name, "LOGIN", "users", target_id=user.id,
        ip_address=request.client.host if request.client else None,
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
async def logout(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await record_audit(db, current_user.id, current_user.name, "LOGOUT", "users", target_id=current_user.id)
    await db.commit()
    return ApiResponse.success(data={"message": "ログアウトしました"})