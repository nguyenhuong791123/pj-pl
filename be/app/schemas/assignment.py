from pydantic import BaseModel, field_validator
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

    @field_validator("allocation_pct")
    @classmethod
    def validate_allocation_pct(cls, v: float) -> float:
        if v < 0 or v > 200:
            raise ValueError("allocation_pct は 0〜200 の範囲で指定してください")
        return v

    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, v: datetime.date, info) -> datetime.date:
        start = info.data.get("start_date")
        if start and v < start:
            raise ValueError("end_date は start_date 以降の日付を指定してください")
        return v


class AssignmentUpdate(BaseModel):
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    allocation_pct: Optional[float] = None
    note: Optional[str] = None
    state_version: int

    @field_validator("allocation_pct")
    @classmethod
    def validate_allocation_pct(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and (v < 0 or v > 200):
            raise ValueError("allocation_pct は 0〜200 の範囲で指定してください")
        return v


class AssignmentStatusUpdate(BaseModel):
    status: str
    note: Optional[str] = None
    state_version: int

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        allowed = {"DRAFT", "PENDING", "APPROVED", "REJECTED", "COMPLETED", "CANCELLED"}
        if v not in allowed:
            raise ValueError(f"status は {allowed} のいずれかで指定してください")
        return v


class WorkLogCreate(BaseModel):
    user_id: str
    project_id: str
    work_date: datetime.date
    hours: float
    description: Optional[str] = None
    idempotency_key: Optional[str] = None

    @field_validator("hours")
    @classmethod
    def validate_hours(cls, v: float) -> float:
        if v <= 0 or v > 24:
            raise ValueError("hours は 0 より大きく 24 以下で指定してください")
        return v


class WorkLogUpdate(BaseModel):
    hours: Optional[float] = None
    description: Optional[str] = None

    @field_validator("hours")
    @classmethod
    def validate_hours(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and (v <= 0 or v > 24):
            raise ValueError("hours は 0 より大きく 24 以下で指定してください")
        return v
