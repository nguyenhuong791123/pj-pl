import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin, require_admin_or_pm
from app.auth.service import hash_password
from app.models.user import User, Department, Skill, UserSkill
from app.schemas.user import UserCreate, UserUpdate, SkillUpdate
from app.core.envelope import ApiResponse
from app.core.exceptions import NotFound, StateVersionMismatch, PermissionDenied
from app.core.audit import record_audit
from typing import Optional

router = APIRouter(prefix="/users", tags=["ユーザー管理"])

# update_user で書き込みを許可するフィールドの許可リスト (SEC-41)
_USER_UPDATE_ALLOWED_FIELDS = {
    "name", "name_kana", "role", "department_id", "employee_type",
    "monthly_cost", "hourly_rate", "capacity_hours_per_day",
    "is_active", "contract_end_date",
}


@router.get("")
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    role: Optional[str] = None,
    department_id: Optional[str] = None,
    is_active: Optional[bool] = None,
    keyword: Optional[str] = None,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    q = select(User).options(selectinload(User.department))
    if role:
        q = q.where(User.role == role)
    if department_id:
        q = q.where(User.department_id == department_id)
    if is_active is not None:
        q = q.where(User.is_active == is_active)
    if keyword:
        q = q.where(User.name.ilike(f"%{keyword}%") | User.email.ilike(f"%{keyword}%"))

    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0

    q = q.order_by(User.name).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    users = result.scalars().all()

    return ApiResponse.success(
        data={
            "items": [_user_to_dict(u, include_cost=current_user.role == "ADMIN") for u in users],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        }
    )


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role not in ("ADMIN", "PM") and current_user.id != user_id:
        raise PermissionDenied()
    result = await db.execute(
        select(User)
        .options(selectinload(User.department), selectinload(User.skills).selectinload(UserSkill.skill))
        .where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise NotFound("ユーザー")
    return ApiResponse.success(
        data=_user_to_dict(user, include_cost=current_user.role == "ADMIN", include_skills=True),
        state_version=user.state_version,
    )


@router.post("")
async def create_user(
    body: UserCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    user = User(
        id=str(uuid.uuid4()),
        email=body.email,
        name=body.name,
        name_kana=body.name_kana,
        role=body.role,
        department_id=body.department_id,
        employee_type=body.employee_type,
        monthly_cost=body.monthly_cost,
        hourly_rate=body.hourly_rate,
        capacity_hours_per_day=body.capacity_hours_per_day,
        is_active=body.is_active,
        contract_end_date=body.contract_end_date,
        password_hash=hash_password(body.password) if body.password else None,
        state_version=1,
    )
    db.add(user)
    await record_audit(db, current_user.id, current_user.name, "CREATE", "users", target_id=user.id, after=body.model_dump(exclude={"password"}))
    await db.commit()
    await db.refresh(user)
    return ApiResponse.success(data=_user_to_dict(user), evidence={"id": user.id}, state_version=user.state_version)


@router.put("/{user_id}")
async def update_user(
    user_id: str,
    body: UserUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise NotFound("ユーザー")
    if user.state_version != body.state_version:
        raise StateVersionMismatch(user.state_version)

    before = _user_to_dict(user)
    # 許可リストに含まれるフィールドのみ更新する (SEC-41)
    update_data = body.model_dump(exclude={"state_version"}, exclude_none=True)
    for field, value in update_data.items():
        if field in _USER_UPDATE_ALLOWED_FIELDS:
            setattr(user, field, value)
    user.state_version += 1

    await record_audit(db, current_user.id, current_user.name, "UPDATE", "users", target_id=user.id, before=before, after=_user_to_dict(user))
    await db.commit()
    await db.refresh(user)
    return ApiResponse.success(data=_user_to_dict(user), evidence={"id": user.id}, state_version=user.state_version)


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    state_version: int = Query(...),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise NotFound("ユーザー")
    if user.id == current_user.id:
        raise PermissionDenied("自分自身は削除できません")
    if user.state_version != state_version:
        raise StateVersionMismatch(user.state_version)

    before = _user_to_dict(user)
    user.is_active = False
    user.state_version += 1
    await record_audit(db, current_user.id, current_user.name, "DELETE", "users", target_id=user.id, before=before)
    await db.commit()
    return ApiResponse.success(data={"message": "無効化しました"}, evidence={"id": user.id})


@router.put("/{user_id}/skills")
async def update_user_skills(
    user_id: str,
    body: SkillUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role != "ADMIN" and current_user.id != user_id:
        raise PermissionDenied()

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise NotFound("ユーザー")

    # 既存スキルを削除
    existing = await db.execute(select(UserSkill).where(UserSkill.user_id == user_id))
    for us in existing.scalars().all():
        await db.delete(us)

    # 新しいスキルを追加
    for skill_id in body.skill_ids:
        db.add(UserSkill(id=str(uuid.uuid4()), user_id=user_id, skill_id=skill_id, level=3))

    await db.commit()
    return ApiResponse.success(data={"message": "スキルを更新しました"}, evidence={"user_id": user_id})


def _user_to_dict(user: User, include_cost: bool = False, include_skills: bool = False) -> dict:
    d = {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "name_kana": user.name_kana,
        "role": user.role,
        "department_id": user.department_id,
        "department_name": user.department.name if user.department else None,
        "employee_type": user.employee_type,
        "capacity_hours_per_day": float(user.capacity_hours_per_day),
        "is_active": user.is_active,
        "contract_end_date": user.contract_end_date.isoformat() if user.contract_end_date else None,
        "avatar_url": user.avatar_url,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "state_version": user.state_version,
    }
    if include_cost:
        d["monthly_cost"] = float(user.monthly_cost) if user.monthly_cost else None
        d["hourly_rate"] = float(user.hourly_rate) if user.hourly_rate else None
    if include_skills and user.skills:
        d["skills"] = [
            {"id": us.skill_id, "name": us.skill.name, "category": us.skill.category, "level": us.level}
            for us in user.skills
        ]
    return d
