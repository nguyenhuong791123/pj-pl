import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin, require_admin_or_pm
from app.models.project import Project, Client
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate, ClientCreate, ClientUpdate
from app.core.envelope import ApiResponse
from app.core.exceptions import NotFound, StateVersionMismatch
from app.core.audit import record_audit
from typing import Optional

router = APIRouter(tags=["プロジェクト・顧客管理"])


# --- クライアント ---
clients_router = APIRouter(prefix="/clients")


@clients_router.get("")
async def list_clients(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    q = select(Client)
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.order_by(Client.name).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    clients = result.scalars().all()
    return ApiResponse.success(data={
        "items": [_client_dict(c) for c in clients],
        "total": total, "page": page, "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    })


@clients_router.post("")
async def create_client(
    body: ClientCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    client = Client(id=str(uuid.uuid4()), **body.model_dump(), state_version=1)
    db.add(client)
    await record_audit(db, current_user.id, current_user.name, "CREATE", "clients", target_id=client.id, after=body.model_dump())
    await db.commit()
    await db.refresh(client)
    return ApiResponse.success(data=_client_dict(client), evidence={"id": client.id})


@clients_router.put("/{client_id}")
async def update_client(
    client_id: str,
    body: ClientUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Client).where(Client.id == client_id))
    client = result.scalar_one_or_none()
    if not client:
        raise NotFound("顧客")
    if client.state_version != body.state_version:
        raise StateVersionMismatch(client.state_version)
    before = _client_dict(client)
    for k, v in body.model_dump(exclude={"state_version"}, exclude_none=True).items():
        setattr(client, k, v)
    client.state_version += 1
    await record_audit(db, current_user.id, current_user.name, "UPDATE", "clients", target_id=client.id, before=before, after=_client_dict(client))
    await db.commit()
    await db.refresh(client)
    return ApiResponse.success(data=_client_dict(client), evidence={"id": client.id})


# --- プロジェクト ---
projects_router = APIRouter(prefix="/projects")


@projects_router.get("")
async def list_projects(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    client_id: Optional[str] = None,
    keyword: Optional[str] = None,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    q = select(Project).options(selectinload(Project.client))
    if status:
        q = q.where(Project.status == status)
    if client_id:
        q = q.where(Project.client_id == client_id)
    if keyword:
        q = q.where(Project.name.ilike(f"%{keyword}%"))
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.order_by(Project.name).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    projects = result.scalars().all()
    return ApiResponse.success(data={
        "items": [_project_dict(p, include_financials=current_user.role == "ADMIN") for p in projects],
        "total": total, "page": page, "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    })


@projects_router.get("/{project_id}")
async def get_project(
    project_id: str,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Project)
        .options(selectinload(Project.client))
        .where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()
    if not project:
        raise NotFound("プロジェクト")
    return ApiResponse.success(
        data=_project_dict(project, include_financials=current_user.role == "ADMIN"),
        state_version=project.state_version,
    )


@projects_router.post("")
async def create_project(
    body: ProjectCreate,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    project = Project(id=str(uuid.uuid4()), **body.model_dump(), state_version=1)
    db.add(project)
    await record_audit(db, current_user.id, current_user.name, "CREATE", "projects", target_id=project.id, after=body.model_dump())
    await db.commit()
    await db.refresh(project)
    return ApiResponse.success(data=_project_dict(project), evidence={"id": project.id})


@projects_router.put("/{project_id}")
async def update_project(
    project_id: str,
    body: ProjectUpdate,
    current_user: User = Depends(require_admin_or_pm),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise NotFound("プロジェクト")
    if project.state_version != body.state_version:
        raise StateVersionMismatch(project.state_version)
    before = _project_dict(project)
    for k, v in body.model_dump(exclude={"state_version"}, exclude_none=True).items():
        setattr(project, k, v)
    project.state_version += 1
    await record_audit(db, current_user.id, current_user.name, "UPDATE", "projects", target_id=project.id, before=before, after=_project_dict(project))
    await db.commit()
    await db.refresh(project)
    return ApiResponse.success(data=_project_dict(project), evidence={"id": project.id})


def _client_dict(c: Client) -> dict:
    return {
        "id": c.id, "name": c.name, "code": c.code,
        "contact_name": c.contact_name, "contact_email": c.contact_email,
        "is_active": c.is_active, "state_version": c.state_version,
    }


def _project_dict(p: Project, include_financials: bool = False) -> dict:
    d = {
        "id": p.id, "name": p.name, "code": p.code,
        "client_id": p.client_id,
        "client_name": p.client.name if p.client else None,
        "pm_user_id": p.pm_user_id,
        "status": p.status,
        "start_date": p.start_date.isoformat() if p.start_date else None,
        "end_date": p.end_date.isoformat() if p.end_date else None,
        "color": p.color,
        "description": p.description,
        "state_version": p.state_version,
    }
    if include_financials:
        d["contract_amount"] = float(p.contract_amount) if p.contract_amount else None
    return d