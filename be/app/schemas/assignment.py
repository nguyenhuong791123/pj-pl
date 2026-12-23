from pydantic import BaseModel
from typing import Optional
import datetime


class AssignmentCreate(BaseModel):
    user_id: str
    project_id: str
    start_date: datetime.date
    end_date: datetime.date
    allocation_pct: float = 100.0
    is_simulated: bool = False
    note: Optional[str] = None
    idempotency_key: Optional[str] = None


class AssignmentUpdate(BaseModel):
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    allocation_pct: Optional[float] = None
    note: Optional[str] = None
    state_version: int


class AssignmentStatusUpdate(BaseModel):
    status: str
    note: Optional[str] = None
    state_version: int


class WorkLogCreate(BaseModel):
    user_id: str
    project_id: str
    work_date: datetime.date
    hours: float
    description: Optional[str] = None
    idempotency_key: Optional[str] = None


class WorkLogUpdate(BaseModel):
    hours: Optional[float] = None
    description: Optional[str] = None