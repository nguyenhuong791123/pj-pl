from pydantic import BaseModel, EmailStr
from typing import Optional
import datetime


class UserCreate(BaseModel):
    email: EmailStr
    name: str
    name_kana: Optional[str] = None
    role: str = "MEMBER"
    department_id: Optional[str] = None
    employee_type: str = "EMPLOYEE"
    monthly_cost: Optional[float] = None
    hourly_rate: Optional[float] = None
    capacity_hours_per_day: float = 8.0
    is_active: bool = True
    contract_end_date: Optional[datetime.date] = None
    password: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    name_kana: Optional[str] = None
    role: Optional[str] = None
    department_id: Optional[str] = None
    employee_type: Optional[str] = None
    monthly_cost: Optional[float] = None
    hourly_rate: Optional[float] = None
    capacity_hours_per_day: Optional[float] = None
    is_active: Optional[bool] = None
    contract_end_date: Optional[datetime.date] = None
    state_version: int


class SkillUpdate(BaseModel):
    skill_ids: list[str]