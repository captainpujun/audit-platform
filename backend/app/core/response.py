"""
智审慧计 - 统一响应格式
"""
from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel
from fastapi.responses import JSONResponse

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """统一响应模型"""

    code: int = 200
    message: str = "success"
    data: Optional[T] = None
    total: Optional[int] = None
    page: Optional[int] = None
    page_size: Optional[int] = None


class PageResponseModel(BaseModel, Generic[T]):
    """分页响应模型"""

    code: int = 200
    message: str = "success"
    data: List[T] = []
    total: int = 0
    page: int = 1
    page_size: int = 20
    total_pages: int = 0


def success_response(
    data: Any = None,
    message: str = "success",
    code: int = 200,
) -> JSONResponse:
    """成功响应"""
    return JSONResponse(
        status_code=200,
        content={
            "code": code,
            "message": message,
            "data": data,
        },
    )


def page_response(
    data: List[Any],
    total: int,
    page: int = 1,
    page_size: int = 20,
    message: str = "success",
) -> JSONResponse:
    """分页响应"""
    total_pages = (total + page_size - 1) // page_size
    return JSONResponse(
        status_code=200,
        content={
            "code": 200,
            "message": message,
            "data": data,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        },
    )


def error_response(
    message: str = "操作失败",
    code: int = 400,
    detail: Any = None,
) -> JSONResponse:
    """错误响应"""
    return JSONResponse(
        status_code=code,
        content={
            "code": code,
            "message": message,
            "detail": detail,
        },
    )
