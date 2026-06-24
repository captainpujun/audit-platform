"""
智审慧计 - 系统设置模块路由
包含：字典管理（类型+数据）和操作日志
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response, error_response
from app.core.exceptions import AuditException
from app.schemas.system import (
    DictTypeCreate, DictTypeUpdate,
    DictDataCreate, DictDataUpdate,
)
from app.services.system import DictTypeService, DictDataService, OperationLogService

router = APIRouter()

# 服务实例
dict_type_service = DictTypeService()
dict_data_service = DictDataService()
operation_log_service = OperationLogService()


# ==================== 字典类型管理 ====================

@router.get("/dict-types", summary="字典类型列表")
async def list_dict_types(
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    status: Optional[int] = Query(None, description="状态筛选"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取字典类型列表"""
    types = await dict_type_service.get_list(db, keyword=keyword, status=status)
    return success_response(data=[t.to_dict() for t in types])


@router.get("/dict-types/{dict_type_id}", summary="字典类型详情")
async def get_dict_type(
    dict_type_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取字典类型详情"""
    dict_type = await dict_type_service.get_by_id(db, dict_type_id)
    if not dict_type:
        raise AuditException(message="字典类型不存在", code=404)
    return success_response(data=dict_type.to_dict())


@router.post("/dict-types", summary="创建字典类型")
async def create_dict_type(
    data: DictTypeCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:dict:manage"])),
):
    """创建字典类型"""
    try:
        dict_type = await dict_type_service.create(db, data)
    except ValueError as e:
        raise AuditException(message=str(e), code=400)
    return success_response(data=dict_type.to_dict(), message="字典类型创建成功")


@router.put("/dict-types/{dict_type_id}", summary="更新字典类型")
async def update_dict_type(
    dict_type_id: int,
    data: DictTypeUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:dict:manage"])),
):
    """更新字典类型"""
    dict_type = await dict_type_service.update(db, dict_type_id, data)
    if not dict_type:
        raise AuditException(message="字典类型不存在", code=404)
    return success_response(data=dict_type.to_dict(), message="字典类型更新成功")


@router.delete("/dict-types/{dict_type_id}", summary="删除字典类型")
async def delete_dict_type(
    dict_type_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:dict:manage"])),
):
    """删除字典类型（同时删除关联字典数据）"""
    success = await dict_type_service.delete(db, dict_type_id)
    if not success:
        raise AuditException(message="字典类型不存在", code=404)
    return success_response(message="字典类型删除成功")


# ==================== 字典数据管理 ====================

@router.get("/dict-data", summary="字典数据列表")
async def list_dict_data(
    dict_code: str = Query(..., description="字典编码"),
    status: Optional[int] = Query(None, description="状态筛选"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """根据字典编码获取字典数据列表"""
    data_list = await dict_data_service.get_list(db, dict_code=dict_code, status=status)
    return success_response(data=[d.to_dict() for d in data_list])


@router.get("/dict-data/{data_id}", summary="字典数据详情")
async def get_dict_data(
    data_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取字典数据详情"""
    dict_data = await dict_data_service.get_by_id(db, data_id)
    if not dict_data:
        raise AuditException(message="字典数据不存在", code=404)
    return success_response(data=dict_data.to_dict())


@router.post("/dict-data", summary="创建字典数据")
async def create_dict_data(
    data: DictDataCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:dict:manage"])),
):
    """创建字典数据"""
    dict_data = await dict_data_service.create(db, data)
    return success_response(data=dict_data.to_dict(), message="字典数据创建成功")


@router.put("/dict-data/{data_id}", summary="更新字典数据")
async def update_dict_data(
    data_id: int,
    data: DictDataUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:dict:manage"])),
):
    """更新字典数据"""
    dict_data = await dict_data_service.update(db, data_id, data)
    if not dict_data:
        raise AuditException(message="字典数据不存在", code=404)
    return success_response(data=dict_data.to_dict(), message="字典数据更新成功")


@router.delete("/dict-data/{data_id}", summary="删除字典数据")
async def delete_dict_data(
    data_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:dict:manage"])),
):
    """删除字典数据"""
    success = await dict_data_service.delete(db, data_id)
    if not success:
        raise AuditException(message="字典数据不存在", code=404)
    return success_response(message="字典数据删除成功")


# ==================== 操作日志 ====================

@router.get("/operation-logs", summary="操作日志列表")
async def list_operation_logs(
    operator: Optional[str] = Query(None, description="操作人"),
    op_type: Optional[str] = Query(None, description="操作类型"),
    date_start: Optional[str] = Query(None, description="开始日期(YYYY-MM-DD)"),
    date_end: Optional[str] = Query(None, description="结束日期(YYYY-MM-DD)"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取操作日志列表（分页）"""
    logs, total = await operation_log_service.get_list(
        db,
        operator=operator,
        op_type=op_type,
        date_start=date_start,
        date_end=date_end,
        page=page,
        page_size=page_size,
    )
    return page_response(
        data=[log.to_dict() for log in logs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/operation-logs/{log_id}", summary="操作日志详情")
async def get_operation_log(
    log_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取操作日志详情"""
    log = await operation_log_service.get_by_id(db, log_id)
    if not log:
        raise AuditException(message="日志不存在", code=404)
    return success_response(data=log.to_dict())
