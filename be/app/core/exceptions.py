from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.envelope import ApiResponse


class StateVersionMismatch(Exception):
    def __init__(self, current_version: int):
        self.current_version = current_version
        super().__init__(f"state_version が一致しません (現在: {current_version})")


class DuplicateIdempotencyKey(Exception):
    def __init__(self, existing_id: str):
        self.existing_id = existing_id
        super().__init__(f"同じ idempotency_key のリクエストが既に処理されています (id: {existing_id})")


class PermissionDenied(Exception):
    def __init__(self, message: str = "この操作を行う権限がありません"):
        super().__init__(message)


class NotFound(Exception):
    def __init__(self, resource: str = "リソース"):
        super().__init__(f"{resource} が見つかりません")


class Unauthorized(Exception):
    def __init__(self, message: str = "認証が必要です"):
        super().__init__(message)


async def state_version_mismatch_handler(request: Request, exc: StateVersionMismatch) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content=ApiResponse.error_response(
            code="CONFLICT",
            message=str(exc),
            detail={"current_version": exc.current_version},
        ).model_dump(),
    )


async def duplicate_idempotency_handler(request: Request, exc: DuplicateIdempotencyKey) -> JSONResponse:
    return JSONResponse(
        status_code=200,
        content=ApiResponse.error_response(
            code="DUPLICATE_REQUEST",
            message=str(exc),
            detail={"existing_id": exc.existing_id},
        ).model_dump(),
    )


async def permission_denied_handler(request: Request, exc: PermissionDenied) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content=ApiResponse.error_response(code="FORBIDDEN", message=str(exc)).model_dump(),
    )


async def not_found_handler(request: Request, exc: NotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content=ApiResponse.error_response(code="NOT_FOUND", message=str(exc)).model_dump(),
    )


async def unauthorized_handler(request: Request, exc: Unauthorized) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content=ApiResponse.error_response(code="UNAUTHORIZED", message=str(exc)).model_dump(),
    )


async def rust_error_handler(request: Request, exc: RuntimeError) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=ApiResponse.error_response(code="INTERNAL_ERROR", message=f"内部処理エラー: {str(exc)}").model_dump(),
    )


async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=ApiResponse.error_response(code="VALIDATION_ERROR", message=str(exc)).model_dump(),
    )
