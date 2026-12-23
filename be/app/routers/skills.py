import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import Skill, User
from app.core.envelope import ApiResponse
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/skills", tags=["スキルマスタ"])


class SkillCreate(BaseModel):
    name: str
    category: str


@router.get("")
async def list_skills(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Skill).order_by(Skill.category, Skill.name))
    skills = result.scalars().all()
    return ApiResponse.success(data={
        "items": [{"id": s.id, "name": s.name, "category": s.category} for s in skills]
    })


@router.post("")
async def create_skill(
    body: SkillCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    skill = Skill(id=str(uuid.uuid4()), name=body.name, category=body.category)
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return ApiResponse.success(data={"id": skill.id, "name": skill.name, "category": skill.category}, evidence={"id": skill.id})