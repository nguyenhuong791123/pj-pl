from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.auth.dependencies import require_admin
from app.models.audit import AuditLog
from app.models.user import User
from app.core.envelope import ApiResponse
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/audit-logs", tags=["監査ログ"])


@router.get("")
async def list_audit_logs(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user_name: Optional[str] = None,
    action: Optional[str] = None,
    target_table: Optional[str] = None,
    from_dt: Optional[datetime] = None,
    to_dt: Optional[datetime] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    q = select(AuditLog)
    if user_name:
        q = q.where(AuditLog.user_name.ilike(f"%{user_name}%"))
    if action:
        q = q.where(AuditLog.action == action)
    if target_table:
        q = q.where(AuditLog.target_table == target_table)
    if from_dt:
        q = q.where(AuditLog.created_at >= from_dt)
    if to_dt:
        q = q.where(AuditLog.created_at <= to_dt)

    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.order_by(AuditLog.created_at.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    logs = result.scalars().all()

    return ApiResponse.success(data={
        "items": [
            {
                "id": l.id,
                "user_id": l.user_id,
                "user_name": l.user_name,
                "action": l.action,
                "target_table": l.target_table,
                "target_id": l.target_id,
                "before_json": l.before_json,
                "after_json": l.after_json,
                "ip_address": l.ip_address,
                "user_agent": l.user_agent,
                "created_at": l.created_at.isoformat() if l.created_at else None,
            }
            for l in logs
        ],
        "total": total, "page": page, "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    })