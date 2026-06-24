"""
智审慧计 - 异常处理模块
"""
from typing import Any, Optional
from fastapi import Request
from fastapi.responses import JSONResponse


class AuditException(Exception):
    """智审慧计基础异常"""

    def __init__(
        self,
        code: int = 500,
        message: str = "服务器内部错误",
        detail: Optional[Any] = None,
    ):
        self.code = code
        self.message = message
        self.detail = detail
        super().__init__(message)


class BusinessException(AuditException):
    """业务逻辑异常"""

    def __init__(self, message: str = "业务处理失败", detail: Optional[Any] = None):
        super().__init__(code=400, message=message, detail=detail)


class NotFoundException(AuditException):
    """资源未找到异常"""

    def __init__(self, resource: str = "资源", resource_id: Any = None):
        message = f"{resource}不存在"
        if resource_id:
            message = f"{resource}({resource_id})不存在"
        super().__init__(code=404, message=message)


class PermissionDeniedException(AuditException):
    """权限拒绝异常"""

    def __init__(self, message: str = "权限不足"):
        super().__init__(code=403, message=message)


class AuthenticationException(AuditException):
    """认证失败异常"""

    def __init__(self, message: str = "认证失败"):
        super().__init__(code=401, message=message)


class ValidationException(AuditException):
    """数据验证异常"""

    def __init__(self, message: str = "数据验证失败", detail: Optional[Any] = None):
        super().__init__(code=422, message=message, detail=detail)


class AIGatewayException(AuditException):
    """AI网关异常"""

    def __init__(self, message: str = "AI服务调用失败", detail: Optional[Any] = None):
        super().__init__(code=502, message=message, detail=detail)


async def audit_exception_handler(request: Request, exc: AuditException) -> JSONResponse:
    """审计异常统一处理器"""
    return JSONResponse(
        status_code=exc.code,
        content={
            "code": exc.code,
            "message": exc.message,
            "detail": exc.detail,
            "path": str(request.url),
        },
    )
