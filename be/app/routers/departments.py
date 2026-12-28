import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import Department, User
from app.core.envelope import ApiResponse
from app.core.exceptions import NotFound, StateVersionMismatch
from pydantic import BaseModel, field_validator
from typing import Optional

router = APIRouter(prefix="/departments", tags=["部署マスタ"])

_NAME_MAX_LEN = 100
_CODE_MAX_LEN = 20


class DeptCreate(BaseModel):
    name: str
    code: str
    parent_id: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) > _NAME_MAX_LEN:
            raise ValueError(f"name は {_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        if len(v) > _CODE_MAX_LEN:
            raise ValueError(f"code は {_CODE_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("parent_id")
    @classmethod
    def validate_parent_id(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 36:
            raise ValueError("parent_id は 36 文字以内で指定してください")
        return v


class DeptUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    parent_id: Optional[str] = None
    state_version: int

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _NAME_MAX_LEN:
            raise ValueError(f"name は {_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CODE_MAX_LEN:
            raise ValueError(f"code は {_CODE_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("parent_id")
    @classmethod
    def validate_parent_id(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 36:
            raise ValueError("parent_id は 36 文字以内で指定してください")
        return v


@router.get("")
async def list_departments(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Department).order_by(Department.name))
    depts = result.scalars().all()
    return ApiResponse.success(data={
        "items": [{"id": d.id, "name": d.name, "code": d.code, "parent_id": d.parent_id, "state_version": d.state_version} for d in depts]
    })


@router.post("")
async def create_department(
    body: DeptCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    dept = Department(id=str(uuid.uuid4()), name=body.name, code=body.code, parent_id=body.parent_id, state_version=1)
    db.add(dept)
    await db.commit()
    await db.refresh(dept)
    return ApiResponse.success(data={"id": dept.id, "name": dept.name, "code": dept.code}, evidence={"id": dept.id})


@router.put("/{dept_id}")
async def update_department(
    dept_id: str,
    body: DeptUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Department).where(Department.id == dept_id))
    dept = result.scalar_one_or_none()
    if not dept:
        raise NotFound("部署")
    if dept.state_version != body.state_version:
        raise StateVersionMismatch(dept.state_version)
    for k, v in body.model_dump(exclude={"state_version"}, exclude_none=True).items():
        setattr(dept, k, v)
    dept.state_version += 1
    await db.commit()
    await db.refresh(dept)
    return ApiResponse.success(data={"id": dept.id, "name": dept.name, "code": dept.code}, evidence={"id": dept.id})
