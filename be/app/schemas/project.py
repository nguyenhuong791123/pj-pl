from pydantic import BaseModel
from typing import Optional
import datetime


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