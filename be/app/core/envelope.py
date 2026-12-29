from typing import Any, Optional
from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str
    detail: Optional[Any] = None


class ApiResponse(BaseModel):
    status: str  # "success" | "error"
    state_version: Optional[int] = None
    data: Optional[Any] = None
    evidence: Optional[dict[str, Any]] = None
    error: Optional[ErrorDetail] = None

    @classmethod
    def success(
        cls,
        data: Any = None,
        state_version: Optional[int] = None,
        evidence: Optional[dict[str, Any]] = None,
    ) -> "ApiResponse":
        return cls(status="success", data=data, state_version=state_version, evidence=evidence)

    @classmethod
    def error_response(
        cls,
        code: str,
        message: str,
        detail: Optional[Any] = None,
        state_version: Optional[int] = None,
    ) -> "ApiResponse":
        return cls(
            status="error",
            state_version=state_version,
            error=ErrorDetail(code=code, message=message, detail=detail),
        )
