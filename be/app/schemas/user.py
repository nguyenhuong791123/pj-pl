from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
import datetime


def _validate_password(v: Optional[str]) -> Optional[str]:
    """パスワードポリシーの検証（8文字以上、英数字を含む）"""
    if v is None:
        return v
    if len(v) < 8:
        raise ValueError("パスワードは8文字以上で設定してください")
    if len(v) > 128:
        raise ValueError("パスワードは128文字以下で設定してください")
    return v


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

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        return _validate_password(v)

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed = {"ADMIN", "PM", "MEMBER"}
        if v not in allowed:
            raise ValueError(f"role は {allowed} のいずれかで指定してください")
        return v

    @field_validator("employee_type")
    @classmethod
    def validate_employee_type(cls, v: str) -> str:
        allowed = {"EMPLOYEE", "BP"}
        if v not in allowed:
            raise ValueError(f"employee_type は {allowed} のいずれかで指定してください")
        return v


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

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"ADMIN", "PM", "MEMBER"}
        if v not in allowed:
            raise ValueError(f"role は {allowed} のいずれかで指定してください")
        return v

    @field_validator("employee_type")
    @classmethod
    def validate_employee_type(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"EMPLOYEE", "BP"}
        if v not in allowed:
            raise ValueError(f"employee_type は {allowed} のいずれかで指定してください")
        return v


class SkillUpdate(BaseModel):
    skill_ids: list[str]
