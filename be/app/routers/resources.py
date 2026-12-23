import asyncio
from datetime import date, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.auth.dependencies import require_admin_or_pm
from app.models.user import User, UserSkill, Skill
from app.models.assignment import Assignment
from app.core.envelope import ApiResponse
from sqlalchemy.orm import selectinload
from typing import Optional

router = APIRouter(prefix="/resources", tags=["リソース検索"])


@router.get("/search")
async def search_resources(
    start_date: date = Query(default=None),
    end_date: date = Query(default=None),
    required_skills: Optional[str] = Query(default=None, description="カンマ区切りのスキル名"),
    max_utilization: float = Query(default=100.0, ge=0, le=200),
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    if not start_date:
        start_date = date.today()
    if not end_date:
        end_date = start_date + timedelta(days=30)

    # メンバー一覧 (スキル付き)
    members_result = await db.execute(
        select(User)
        .options(selectinload(User.skills).selectinload(UserSkill.skill))
        .where(User.is_active == True)
        .order_by(User.name)
    )
    members_db = members_result.scalars().all()

    # アサイン一覧
    assign_result = await db.execute(
        select(Assignment).where(
            Assignment.start_date <= end_date,
            Assignment.end_date >= start_date,
            Assignment.status.in_(["APPROVED", "PENDING"]),
        )
    )
    assignments_db = assign_result.scalars().all()

    # スキルフィルター
    skill_names: list[str] = []
    if required_skills:
        skill_names = [s.strip() for s in required_skills.split(",") if s.strip()]

    # Rust 拡張で検索
    try:
        import resource_core

        members_list = [
            {
                "id": m.id,
                "name": m.name,
                "skills": [us.skill.name for us in m.skills if us.skill],
                "capacity_hours_per_day": float(m.capacity_hours_per_day),
            }
            for m in members_db
        ]
        assignments_list = [
            {
                "member_id": a.user_id,
                "project_id": a.project_id,
                "start_date": a.start_date.isoformat(),
                "end_date": a.end_date.isoformat(),
                "allocation_pct": float(a.allocation_pct),
                "is_confirmed": a.status == "APPROVED",
            }
            for a in assignments_db
        ]

        results = await asyncio.to_thread(
            resource_core.search_available_resources,
            members_list,
            assignments_list,
            skill_names,
            start_date.isoformat(),
            end_date.isoformat(),
            max_utilization,
        )

        items = [
            {
                "member_id": r["member_id"],
                "name": r["name"],
                "available_hours": round(float(r["available_hours"]), 1),
                "utilization_pct": round(float(r["utilization_pct"]), 1),
                "matched_skills": r["matched_skills"],
            }
            for r in results
        ]

    except Exception:
        # Rust 拡張が使えない場合のフォールバック
        items = []
        total_days = (end_date - start_date).days + 1
        business_days = sum(
            1 for i in range(total_days)
            if (start_date + timedelta(days=i)).weekday() < 5
        )

        for m in members_db:
            # スキルフィルター
            member_skill_names = [us.skill.name for us in m.skills if us.skill]
            if skill_names:
                matched = [s for s in skill_names if s in member_skill_names]
                if not matched:
                    continue
            else:
                matched = []

            # 稼働率計算
            total_pct = 0.0
            for a in assignments_db:
                if a.user_id == m.id:
                    total_pct += float(a.allocation_pct)

            avg_util = total_pct / max(business_days, 1)
            if avg_util > max_utilization:
                continue

            capacity = float(m.capacity_hours_per_day)
            available_hours = capacity * business_days * (1.0 - avg_util / 100.0)

            items.append({
                "member_id": m.id,
                "name": m.name,
                "available_hours": round(max(available_hours, 0.0), 1),
                "utilization_pct": round(avg_util, 1),
                "matched_skills": matched,
            })

        items.sort(key=lambda x: x["available_hours"], reverse=True)

    return ApiResponse.success(data={"items": items})
