import re
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
import datetime

# パスワード複雑さ要件: 大文字・小文字・数字を各1文字以上含む
_PASSWORD_RE = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).+$')

_NAME_MAX_LEN = 100
_NAME_KANA_MAX_LEN = 100
_ROLE_ALLOWED = {"ADMIN", "PM", "MEMBER"}
_EMPLOYEE_TYPE_ALLOWED = {"EMPLOYEE", "BP"}


def _validate_password(v: Optional[str]) -> Optional[str]:
    """パスワードポリシーの検証（8文字以上、大文字・小文字・数字を各1文字以上含む）"""
    if v is None:
        return v
    if len(v) < 8:
        raise ValueError("パスワードは8文字以上で設定してください")
    if len(v) > 128:
        raise ValueError("パスワードは128文字以下で設定してください")
    if not _PASSWORD_RE.match(v):
        raise ValueError(
            "パスワードには大文字・小文字・数字をそれぞれ1文字以上含めてください"
        )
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

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) > _NAME_MAX_LEN:
            raise ValueError(f"name は {_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("name_kana")
    @classmethod
    def validate_name_kana(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _NAME_KANA_MAX_LEN:
            raise ValueError(f"name_kana は {_NAME_KANA_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("department_id")
    @classmethod
    def validate_department_id(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 36:
            raise ValueError("department_id は 36 文字以内で指定してください")
        return v

    @field_validator("capacity_hours_per_day")
    @classmethod
    def validate_capacity(cls, v: float) -> float:
        if v <= 0 or v > 24:
            raise ValueError("capacity_hours_per_day は 0 より大きく 24 以下で指定してください")
        return v

    @field_validator("monthly_cost")
    @classmethod
    def validate_monthly_cost(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("monthly_cost は 0 以上で指定してください")
        return v

    @field_validator("hourly_rate")
    @classmethod
    def validate_hourly_rate(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("hourly_rate は 0 以上で指定してください")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        return _validate_password(v)

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        if v not in _ROLE_ALLOWED:
            raise ValueError(f"role は {_ROLE_ALLOWED} のいずれかで指定してください")
        return v

    @field_validator("employee_type")
    @classmethod
    def validate_employee_type(cls, v: str) -> str:
        if v not in _EMPLOYEE_TYPE_ALLOWED:
            raise ValueError(f"employee_type は {_EMPLOYEE_TYPE_ALLOWED} のいずれかで指定してください")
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

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _NAME_MAX_LEN:
            raise ValueError(f"name は {_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("name_kana")
    @classmethod
    def validate_name_kana(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _NAME_KANA_MAX_LEN:
            raise ValueError(f"name_kana は {_NAME_KANA_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("capacity_hours_per_day")
    @classmethod
    def validate_capacity(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and (v <= 0 or v > 24):
            raise ValueError("capacity_hours_per_day は 0 より大きく 24 以下で指定してください")
        return v

    @field_validator("monthly_cost")
    @classmethod
    def validate_monthly_cost(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("monthly_cost は 0 以上で指定してください")
        return v

    @field_validator("hourly_rate")
    @classmethod
    def validate_hourly_rate(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("hourly_rate は 0 以上で指定してください")
        return v

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if v not in _ROLE_ALLOWED:
            raise ValueError(f"role は {_ROLE_ALLOWED} のいずれかで指定してください")
        return v

    @field_validator("employee_type")
    @classmethod
    def validate_employee_type(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if v not in _EMPLOYEE_TYPE_ALLOWED:
            raise ValueError(f"employee_type は {_EMPLOYEE_TYPE_ALLOWED} のいずれかで指定してください")
        return v


class SkillUpdate(BaseModel):
    skill_ids: list[str]

    @field_validator("skill_ids")
    @classmethod
    def validate_skill_ids(cls, v: list[str]) -> list[str]:
        for sid in v:
            if len(sid) > 36:
                raise ValueError("skill_id は 36 文字以内で指定してください")
        return v
