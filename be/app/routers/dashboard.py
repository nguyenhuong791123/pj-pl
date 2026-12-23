from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case
from sqlalchemy.orm import selectinload
from datetime import date, timedelta
import asyncio
from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.project import Project
from app.models.assignment import Assignment, WorkLog
from app.core.envelope import ApiResponse
from app.config import get_settings

router = APIRouter(prefix="/dashboard", tags=["ダッシュボード"])


@router.get("")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    six_months_later = today + timedelta(days=180)
    one_month_ago = today - timedelta(days=30)

    # アクティブメンバー数
    member_count_result = await db.execute(
        select(func.count(User.id)).where(User.is_active == True)
    )
    total_members = member_count_result.scalar() or 0

    # アクティブプロジェクト数
    project_count_result = await db.execute(
        select(func.count(Project.id)).where(Project.status == "ACTIVE")
    )
    active_projects = project_count_result.scalar() or 0

    # 承認待ちアサイン数
    pending_result = await db.execute(
        select(func.count(Assignment.id)).where(Assignment.status == "PENDING")
    )
    pending_assignments = pending_result.scalar() or 0

    # 過稼働メンバー (稼働率120%以上) の検出
    # 今月のアサインから集計
    overload_result = await db.execute(
        select(
            Assignment.user_id,
            func.sum(Assignment.allocation_pct).label("total_pct"),
        )
        .where(
            Assignment.start_date <= today,
            Assignment.end_date >= today,
            Assignment.status.in_(["APPROVED", "PENDING"]),
        )
        .group_by(Assignment.user_id)
        .having(func.sum(Assignment.allocation_pct) >= 120)
    )
    overloaded_members = overload_result.fetchall()

    # 月別稼働データ (過去6ヶ月)
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = date(today.year, today.month, 1) - timedelta(days=30 * i)
        month_start = date(month_start.year, month_start.month, 1)
        if month_start.month == 12:
            month_end = date(month_start.year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = date(month_start.year, month_start.month + 1, 1) - timedelta(days=1)

        wl_result = await db.execute(
            select(func.sum(WorkLog.hours)).where(
                WorkLog.work_date >= month_start,
                WorkLog.work_date <= month_end,
            )
        )
        total_hours = float(wl_result.scalar() or 0)

        assign_result = await db.execute(
            select(func.count(Assignment.id)).where(
                Assignment.start_date <= month_end,
                Assignment.end_date >= month_start,
                Assignment.status.in_(["APPROVED"]),
            )
        )
        assign_count = assign_result.scalar() or 0

        monthly_data.append({
            "month": month_start.strftime("%Y年%m月"),
            "month_key": month_start.strftime("%Y-%m"),
            "work_hours": total_hours,
            "assignments": assign_count,
        })

    # アラート一覧
    alerts = []
    for member_id, total_pct in overloaded_members:
        user_result = await db.execute(select(User).where(User.id == member_id))
        user = user_result.scalar_one_or_none()
        if user:
            alerts.append({
                "type": "OVERLOAD",
                "severity": "HIGH",
                "message": f"{user.name} の稼働率が {total_pct:.0f}% です（過稼働）",
                "user_id": member_id,
                "user_name": user.name,
            })

    # BP 契約終了間近 (30日以内)
    bp_result = await db.execute(
        select(User).where(
            User.employee_type == "BP",
            User.contract_end_date != None,
            User.contract_end_date <= today + timedelta(days=30),
            User.contract_end_date >= today,
            User.is_active == True,
        )
    )
    bp_users = bp_result.scalars().all()
    for bp in bp_users:
        alerts.append({
            "type": "BP_CONTRACT_EXPIRY",
            "severity": "MEDIUM",
            "message": f"{bp.name} の契約終了日が {bp.contract_end_date} です",
            "user_id": bp.id,
            "user_name": bp.name,
        })

    # 未承認アサイン
    if pending_assignments > 0:
        alerts.append({
            "type": "PENDING_APPROVAL",
            "severity": "LOW",
            "message": f"{pending_assignments} 件のアサインが承認待ちです",
        })

    return ApiResponse.success(
        data={
            "kpi": {
                "total_members": total_members,
                "active_projects": active_projects,
                "pending_assignments": pending_assignments,
                "overloaded_members": len(overloaded_members),
            },
            "monthly_data": monthly_data,
            "alerts": alerts,
        }
    )