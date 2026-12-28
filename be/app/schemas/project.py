from pydantic import BaseModel, field_validator
from typing import Optional
import datetime

_ALLOWED_STATUSES = {"ACTIVE", "PLANNING", "COMPLETED", "CANCELLED", "ON_HOLD"}


class ClientCreate(BaseModel):
    name: str
    code: str
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    is_active: bool = True


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    is_active: Optional[bool] = None
    state_version: int


class ProjectCreate(BaseModel):
    name: str
    code: str
    client_id: str
    pm_user_id: Optional[str] = None
    status: str = "ACTIVE"
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    contract_amount: Optional[float] = None
    color: str = "#6366f1"
    description: Optional[str] = None

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in _ALLOWED_STATUSES:
            raise ValueError(f"status は {_ALLOWED_STATUSES} のいずれかで指定してください")
        return v

    @field_validator("contract_amount")
    @classmethod
    def validate_contract_amount(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("contract_amount は 0 以上で指定してください")
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    client_id: Optional[str] = None
    pm_user_id: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    contract_amount: Optional[float] = None
    color: Optional[str] = None
    description: Optional[str] = None
    state_version: int

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in _ALLOWED_STATUSES:
            raise ValueError(f"status は {_ALLOWED_STATUSES} のいずれかで指定してください")
        return v

    @field_validator("contract_amount")
    @classmethod
    def validate_contract_amount(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("contract_amount は 0 以上で指定してください")
        return v
