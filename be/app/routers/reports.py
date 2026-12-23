from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.auth.dependencies import require_admin
from app.models.user import User
from app.models.project import Project
from app.models.assignment import WorkLog
from app.core.envelope import ApiResponse
from datetime import date
from typing import Optional

router = APIRouter(prefix="/reports", tags=["レポート"])


@router.get("/gross-profit")
async def gross_profit_report(
    year: int = Query(default=None),
    month: int = Query(default=None),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    if not year:
        year = today.year
    if not month:
        month = today.month

    # プロジェクト一覧取得
    projects_result = await db.execute(select(Project))
    projects = projects_result.scalars().all()

    report_items = []
    for p in projects:
        # 当月工数取得
        wl_result = await db.execute(
            select(func.sum(WorkLog.hours)).where(
                WorkLog.project_id == p.id,
                func.extract("year", WorkLog.work_date) == year,
                func.extract("month", WorkLog.work_date) == month,
            )
        )
        total_hours = float(wl_result.scalar() or 0)

        # メンバー別コスト計算
        wl_detail = await db.execute(
            select(WorkLog.user_id, func.sum(WorkLog.hours).label("hours"))
            .where(
                WorkLog.project_id == p.id,
                func.extract("year", WorkLog.work_date) == year,
                func.extract("month", WorkLog.work_date) == month,
            )
            .group_by(WorkLog.user_id)
        )
        total_cost = 0.0
        for user_id, hours in wl_detail.fetchall():
            user_result = await db.execute(select(User).where(User.id == user_id))
            user = user_result.scalar_one_or_none()
            if user and user.hourly_rate:
                total_cost += float(user.hourly_rate) * float(hours)

        contract_amount = float(p.contract_amount) if p.contract_amount else 0.0
        # 月割り収益 (契約額 / 12ヶ月 として概算)
        monthly_revenue = contract_amount / 12 if contract_amount > 0 else 0.0
        gross_profit = monthly_revenue - total_cost
        margin_rate = (gross_profit / monthly_revenue * 100) if monthly_revenue > 0 else 0.0

        report_items.append({
            "project_id": p.id,
            "project_name": p.name,
            "total_hours": total_hours,
            "total_cost": round(total_cost, 0),
            "monthly_revenue": round(monthly_revenue, 0),
            "gross_profit": round(gross_profit, 0),
            "margin_rate": round(margin_rate, 1),
        })

    total_revenue = sum(r["monthly_revenue"] for r in report_items)
    total_cost = sum(r["total_cost"] for r in report_items)
    total_profit = sum(r["gross_profit"] for r in report_items)

    return ApiResponse.success(data={
        "year": year,
        "month": month,
        "items": report_items,
        "summary": {
            "total_revenue": total_revenue,
            "total_cost": total_cost,
            "total_profit": total_profit,
            "avg_margin_rate": round(total_profit / total_revenue * 100, 1) if total_revenue > 0 else 0.0,
        },
    })