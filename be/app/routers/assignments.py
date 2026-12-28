import uuid
import asyncio
from datetime import date, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin, require_admin_or_pm
from app.models.user import User
from app.models.project import Project
from app.models.assignment import Assignment, WorkLog
from app.schemas.assignment import AssignmentCreate, AssignmentUpdate, AssignmentStatusUpdate, WorkLogCreate, WorkLogUpdate
from app.core.envelope import ApiResponse
from app.core.exceptions import NotFound, StateVersionMismatch, PermissionDenied, DuplicateIdempotencyKey
from app.core.audit import record_audit
from typing import Optional

router = APIRouter(tags=["アサイン管理"])

assignments_router = APIRouter(prefix="/assignments")
worklogs_router = APIRouter(prefix="/work-logs")


# ワークフロー遷移定義
VALID_TRANSITIONS = {
    "DRAFT": ["PENDING", "CANCELLED"],
    "PENDING": ["APPROVED", "REJECTED"],
    "APPROVED": ["COMPLETED", "CANCELLED"],
    "REJECTED": ["DRAFT"],
    "COMPLETED": [],
    "CANCELLED": [],
}

# MEMBER が実行できる遷移（自分のアサインのみ）
_MEMBER_ALLOWED_TRANSITIONS = {"DRAFT": ["PENDING", "CANCELLED"]}

# 文字列フィールドの最大長定義
_NOTE_MAX_LEN = 1000
_DESCRIPTION_MAX_LEN = 2000
_IDEMPOTENCY_KEY_MAX_LEN = 100


@assignments_router.get("")
async def list_assignments(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    user_id: Optional[str] = None,
    project_id: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = select(Assignment).options(
        selectinload(Assignment.user),
        selectinload(Assignment.project).selectinload(Project.client),
    )
    if current_user.role == "MEMBER":
        q = q.where(Assignment.user_id == current_user.id)
    elif user_id:
        q = q.where(Assignment.user_id == user_id)
    if project_id:
        q = q.where(Assignment.project_id == project_id)
    if status:
        # 許可リストによるステータス検証
        allowed_statuses = {"DRAFT", "PENDING", "APPROVED", "REJECTED", "COMPLETED", "CANCELLED"}
        if status not in allowed_statuses:
            raise ValueError(f"status は {allowed_statuses} のいずれかで指定してください")
        q = q.where(Assignment.status == status)
    if start_date:
        q = q.where(Assignment.end_date >= start_date)
    if end_date:
        q = q.where(Assignment.start_date <= end_date)

    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.order_by(Assignment.start_date.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    assignments = result.scalars().all()

    return ApiResponse.success(data={
        "items": [_assignment_dict(a) for a in assignments],
        "total": total, "page": page, "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    })


@assignments_router.get("/gantt")
async def get_gantt(
    start_date: date = Query(default=None),
    end_date: date = Query(default=None),
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = start_date + timedelta(days=180)

    # アサインデータ取得
    assign_result = await db.execute(
        select(Assignment)
        .options(selectinload(Assignment.user), selectinload(Assignment.project))
        .where(
            Assignment.start_date <= end_date,
            Assignment.end_date >= start_date,
            Assignment.status.in_(["APPROVED", "PENDING", "DRAFT"]),
        )
    )
    assignments_db = assign_result.scalars().all()

    # メンバーデータ取得
    member_result = await db.execute(
        select(User).where(User.is_active == True).order_by(User.name)
    )
    members_db = member_result.scalars().all()

    # プロジェクトデータ取得
    project_result = await db.execute(select(Project))
    projects_db = project_result.scalars().all()

    # Rust で Gantt データ生成
    try:
        import resource_core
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
        members_list = [
            {
                "id": m.id,
                "name": m.name,
                "skills": [],
                "capacity_hours_per_day": float(m.capacity_hours_per_day),
            }
            for m in members_db
        ]
        projects_list = [
            {"id": p.id, "name": p.name, "color": p.color}
            for p in projects_db
        ]
        gantt_data = await asyncio.to_thread(
            resource_core.build_gantt_data,
            assignments_list, members_list, projects_list,
            start_date.isoformat(), end_date.isoformat(),
        )
    except Exception as e:
        # Rust 拡張のフォールバック
        gantt_data = {
            "rows": [
                {
                    "member_id": m.id,
                    "member_name": m.name,
                    "bars": [
                        {
                            "assignment_id": a.id,
                            "project_id": a.project_id,
                            "project_name": a.project.name if a.project else "",
                            "color": a.project.color if a.project else "#6366f1",
                            "start_date": a.start_date.isoformat(),
                            "end_date": a.end_date.isoformat(),
                            "allocation_pct": float(a.allocation_pct),
                            "is_confirmed": a.status == "APPROVED",
                            "offset_pct": 0,
                            "width_pct": 10,
                        }
                        for a in assignments_db if a.user_id == m.id
                    ],
                }
                for m in members_db
            ],
            "time_range": [],
        }

    return ApiResponse.success(data=gantt_data)


@assignments_router.post("")
async def create_assignment(
    body: AssignmentCreate,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    # 文字列フィールドの長さ検証
    if body.note and len(body.note) > _NOTE_MAX_LEN:
        raise ValueError(f"note は {_NOTE_MAX_LEN} 文字以内で指定してください")
    if body.idempotency_key and len(body.idempotency_key) > _IDEMPOTENCY_KEY_MAX_LEN:
        raise ValueError(f"idempotency_key は {_IDEMPOTENCY_KEY_MAX_LEN} 文字以内で指定してください")

    # べき等キーチェック
    if body.idempotency_key:
        existing = await db.execute(
            select(Assignment).where(Assignment.idempotency_key == body.idempotency_key)
        )
        ex = existing.scalar_one_or_none()
        if ex:
            raise DuplicateIdempotencyKey(ex.id)

    assignment = Assignment(
        id=str(uuid.uuid4()),
        user_id=body.user_id,
        project_id=body.project_id,
        start_date=body.start_date,
        end_date=body.end_date,
        allocation_pct=body.allocation_pct,
        status="DRAFT",
        is_simulated=body.is_simulated,
        note=body.note,
        requested_by=current_user.id,
        idempotency_key=body.idempotency_key,
        state_version=1,
    )
    db.add(assignment)
    await record_audit(db, current_user.id, current_user.name, "CREATE", "assignments", target_id=assignment.id, after=body.model_dump())
    await db.commit()
    await db.refresh(assignment)
    return ApiResponse.success(data=_assignment_dict(assignment), evidence={"id": assignment.id}, state_version=1)


@assignments_router.put("/{assignment_id}")
async def update_assignment(
    assignment_id: str,
    body: AssignmentUpdate,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    # 文字列フィールドの長さ検証
    if body.note and len(body.note) > _NOTE_MAX_LEN:
        raise ValueError(f"note は {_NOTE_MAX_LEN} 文字以内で指定してください")

    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise NotFound("アサイン")
    if assignment.state_version != body.state_version:
        raise StateVersionMismatch(assignment.state_version)

    before = _assignment_dict(assignment)
    for k, v in body.model_dump(exclude={"state_version"}, exclude_none=True).items():
        setattr(assignment, k, v)
    assignment.state_version += 1

    await record_audit(db, current_user.id, current_user.name, "UPDATE", "assignments", target_id=assignment.id, before=before, after=_assignment_dict(assignment))
    await db.commit()
    await db.refresh(assignment)
    return ApiResponse.success(data=_assignment_dict(assignment), evidence={"id": assignment.id}, state_version=assignment.state_version)


@assignments_router.post("/{assignment_id}/status")
async def update_assignment_status(
    assignment_id: str,
    body: AssignmentStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 文字列フィールドの長さ検証
    if body.note and len(body.note) > _NOTE_MAX_LEN:
        raise ValueError(f"note は {_NOTE_MAX_LEN} 文字以内で指定してください")

    result = await db.execute(
        select(Assignment)
        .options(selectinload(Assignment.user), selectinload(Assignment.project))
        .where(Assignment.id == assignment_id)
    )
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise NotFound("アサイン")
    if assignment.state_version != body.state_version:
        raise StateVersionMismatch(assignment.state_version)

    # 権限チェック (SEC-02)
    if current_user.role == "MEMBER":
        # MEMBER は自分のアサインのみ、許可された遷移のみ実行可能
        if assignment.user_id != current_user.id:
            raise PermissionDenied("他のメンバーのアサインは変更できません")
        allowed_for_member = _MEMBER_ALLOWED_TRANSITIONS.get(assignment.status, [])
        if body.status not in allowed_for_member:
            raise PermissionDenied(f"MEMBER は {assignment.status} から {body.status} への遷移は実行できません")
    elif body.status == "APPROVED" and current_user.role != "ADMIN":
        raise PermissionDenied("承認は ADMIN のみ可能です")
    elif body.status == "REJECTED" and current_user.role not in ("ADMIN", "PM"):
        raise PermissionDenied()

    # 遷移検証
    allowed = VALID_TRANSITIONS.get(assignment.status, [])
    if body.status not in allowed:
        raise ValueError(f"ステータス {assignment.status} から {body.status} への遷移は許可されていません")

    before = _assignment_dict(assignment)
    assignment.status = body.status
    if body.note:
        assignment.note = body.note
    if body.status == "APPROVED":
        assignment.approved_by = current_user.id
        from datetime import datetime, timezone
        assignment.approved_at = datetime.now(timezone.utc)
    assignment.state_version += 1

    await record_audit(db, current_user.id, current_user.name, f"STATUS_{body.status}", "assignments", target_id=assignment.id, before=before, after=_assignment_dict(assignment))
    await db.commit()
    return ApiResponse.success(data=_assignment_dict(assignment), evidence={"id": assignment.id}, state_version=assignment.state_version)


# --- 工数ログ ---
@worklogs_router.get("")
async def list_work_logs(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user_id: Optional[str] = None,
    project_id: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = select(WorkLog).options(
        selectinload(WorkLog.user),
        selectinload(WorkLog.project),
    )
    if current_user.role == "MEMBER":
        q = q.where(WorkLog.user_id == current_user.id)
    elif user_id:
        q = q.where(WorkLog.user_id == user_id)
    if project_id:
        q = q.where(WorkLog.project_id == project_id)
    if start_date:
        q = q.where(WorkLog.work_date >= start_date)
    if end_date:
        q = q.where(WorkLog.work_date <= end_date)

    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.order_by(WorkLog.work_date.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    logs = result.scalars().all()

    return ApiResponse.success(data={
        "items": [_worklog_dict(wl) for wl in logs],
        "total": total, "page": page, "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    })


@worklogs_router.post("")
async def create_work_log(
    body: WorkLogCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role == "MEMBER" and body.user_id != current_user.id:
        raise PermissionDenied("自分以外の工数は登録できません")

    # 文字列フィールドの長さ検証
    if body.description and len(body.description) > _DESCRIPTION_MAX_LEN:
        raise ValueError(f"description は {_DESCRIPTION_MAX_LEN} 文字以内で指定してください")
    if body.idempotency_key and len(body.idempotency_key) > _IDEMPOTENCY_KEY_MAX_LEN:
        raise ValueError(f"idempotency_key は {_IDEMPOTENCY_KEY_MAX_LEN} 文字以内で指定してください")

    # べき等キーチェック
    if body.idempotency_key:
        existing = await db.execute(
            select(WorkLog).where(WorkLog.idempotency_key == body.idempotency_key)
        )
        ex = existing.scalar_one_or_none()
        if ex:
            raise DuplicateIdempotencyKey(ex.id)

    # Race Condition 対策: SELECT FOR UPDATE で同一 (user_id, project_id, work_date) の
    # 重複レコードを排他ロックしてからチェックする
    existing_log = await db.execute(
        select(WorkLog)
        .where(
            WorkLog.user_id == body.user_id,
            WorkLog.project_id == body.project_id,
            WorkLog.work_date == body.work_date,
        )
        .with_for_update()
    )
    if existing_log.scalar_one_or_none():
        raise DuplicateIdempotencyKey(
            f"{body.user_id}/{body.project_id}/{body.work_date}"
        )

    wl = WorkLog(
        id=str(uuid.uuid4()),
        user_id=body.user_id,
        project_id=body.project_id,
        work_date=body.work_date,
        hours=body.hours,
        description=body.description,
        idempotency_key=body.idempotency_key,
    )
    db.add(wl)
    await record_audit(db, current_user.id, current_user.name, "CREATE", "work_logs", target_id=wl.id, after=body.model_dump())
    await db.commit()
    await db.refresh(wl)
    return ApiResponse.success(data=_worklog_dict(wl), evidence={"id": wl.id})


def _assignment_dict(a: Assignment) -> dict:
    return {
        "id": a.id,
        "user_id": a.user_id,
        "user_name": a.user.name if a.user else None,
        "project_id": a.project_id,
        "project_name": a.project.name if a.project else None,
        "project_color": a.project.color if a.project else "#6366f1",
        "start_date": a.start_date.isoformat(),
        "end_date": a.end_date.isoformat(),
        "allocation_pct": float(a.allocation_pct),
        "status": a.status,
        "is_simulated": a.is_simulated,
        "note": a.note,
        "requested_by": a.requested_by,
        "approved_by": a.approved_by,
        "approved_at": a.approved_at.isoformat() if a.approved_at else None,
        "created_at": a.created_at.isoformat() if a.created_at else None,
        "state_version": a.state_version,
    }


def _worklog_dict(wl: WorkLog) -> dict:
    return {
        "id": wl.id,
        "user_id": wl.user_id,
        "user_name": wl.user.name if wl.user else None,
        "project_id": wl.project_id,
        "project_name": wl.project.name if wl.project else None,
        "work_date": wl.work_date.isoformat(),
        "hours": float(wl.hours),
        "description": wl.description,
        "created_at": wl.created_at.isoformat() if wl.created_at else None,
    }
