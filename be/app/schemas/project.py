from pydantic import BaseModel, field_validator
from typing import Optional
import datetime

_ALLOWED_STATUSES = {"ACTIVE", "PLANNING", "COMPLETED", "CANCELLED", "ON_HOLD"}
_COLOR_MAX_LEN = 10
_CODE_MAX_LEN = 20
_NAME_MAX_LEN = 200
_DESCRIPTION_MAX_LEN = 2000
_CONTACT_NAME_MAX_LEN = 100
_CONTACT_EMAIL_MAX_LEN = 255
_CLIENT_CODE_MAX_LEN = 20
_CLIENT_NAME_MAX_LEN = 200


class ClientCreate(BaseModel):
    name: str
    code: str
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) > _CLIENT_NAME_MAX_LEN:
            raise ValueError(f"name は {_CLIENT_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        if len(v) > _CLIENT_CODE_MAX_LEN:
            raise ValueError(f"code は {_CLIENT_CODE_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("contact_name")
    @classmethod
    def validate_contact_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CONTACT_NAME_MAX_LEN:
            raise ValueError(f"contact_name は {_CONTACT_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("contact_email")
    @classmethod
    def validate_contact_email(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CONTACT_EMAIL_MAX_LEN:
            raise ValueError(f"contact_email は {_CONTACT_EMAIL_MAX_LEN} 文字以内で指定してください")
        return v


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    is_active: Optional[bool] = None
    state_version: int

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CLIENT_NAME_MAX_LEN:
            raise ValueError(f"name は {_CLIENT_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CLIENT_CODE_MAX_LEN:
            raise ValueError(f"code は {_CLIENT_CODE_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("contact_name")
    @classmethod
    def validate_contact_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CONTACT_NAME_MAX_LEN:
            raise ValueError(f"contact_name は {_CONTACT_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("contact_email")
    @classmethod
    def validate_contact_email(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CONTACT_EMAIL_MAX_LEN:
            raise ValueError(f"contact_email は {_CONTACT_EMAIL_MAX_LEN} 文字以内で指定してください")
        return v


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

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) > _NAME_MAX_LEN:
            raise ValueError(f"name は {_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        if len(v) > _CODE_MAX_LEN:
            raise ValueError(f"code は {_CODE_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: str) -> str:
        if len(v) > _COLOR_MAX_LEN:
            raise ValueError(f"color は {_COLOR_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _DESCRIPTION_MAX_LEN:
            raise ValueError(f"description は {_DESCRIPTION_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("client_id")
    @classmethod
    def validate_client_id(cls, v: str) -> str:
        if len(v) > 36:
            raise ValueError("client_id は 36 文字以内で指定してください")
        return v

    @field_validator("pm_user_id")
    @classmethod
    def validate_pm_user_id(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 36:
            raise ValueError("pm_user_id は 36 文字以内で指定してください")
        return v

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

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _NAME_MAX_LEN:
            raise ValueError(f"name は {_NAME_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _CODE_MAX_LEN:
            raise ValueError(f"code は {_CODE_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _COLOR_MAX_LEN:
            raise ValueError(f"color は {_COLOR_MAX_LEN} 文字以内で指定してください")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _DESCRIPTION_MAX_LEN:
            raise ValueError(f"description は {_DESCRIPTION_MAX_LEN} 文字以内で指定してください")
        return v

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
