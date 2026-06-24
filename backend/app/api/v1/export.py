"""
智审慧计 - 通用导出模块路由
prefix = /export
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user
from app.core.response import success_response
from app.core.exceptions import AuditException
from app.services.export import export_service

router = APIRouter()


@router.get("/templates", summary="获取导出模板列表")
async def list_templates(
    current_user: dict = Depends(get_current_user),
):
    """获取所有可用的导出模板"""
    templates = export_service.list_templates()
    return success_response(data=templates)


@router.get("/templates/{template_name}", summary="获取模板列配置")
async def get_template(
    template_name: str,
    current_user: dict = Depends(get_current_user),
):
    """获取指定模板的列配置"""
    template = export_service.get_template(template_name)
    if not template:
        raise AuditException(message=f"模板 '{template_name}' 不存在", code=404)
    return success_response(data=template)


@router.post("/generate", summary="生成导出文件")
async def generate_export(
    template: str = Body(..., description="模板名称"),
    format: str = Body("xlsx", description="导出格式: xlsx / csv"),
    filters: Optional[dict] = Body(None, description="筛选条件"),
    custom_columns: Optional[List[dict]] = Body(None, description="自定义列配置，覆盖模板列"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """
    通用导出接口

    1. 根据 template 获取列配置
    2. 根据 template + filters 查询数据
    3. 按 format 导出并返回文件流
    """
    # 获取模板
    tpl = export_service.get_template(template)
    if not tpl:
        raise AuditException(message=f"模板 '{template}' 不存在", code=404)

    columns = custom_columns if custom_columns else tpl["columns"]
    module = tpl["module"]
    label = tpl["label"]

    # 根据模块查询数据
    data = await _query_module_data(db, module, template, filters or {})

    # 生成文件
    return export_service.do_export(
        data=data,
        columns=columns,
        filename=f"{template}_{_get_timestamp()}",
        fmt=format,
        sheet_name=label,
        title=label,
    )


async def _query_module_data(
    db: AsyncSession, module: str, template: str, filters: dict
) -> list:
    """根据模块和模板查询数据"""
    from app.models.inventory_analysis import (
        InventoryProduct, InventoryLedger, InventoryAnalysisResult,
    )
    from app.models.audit_project import AuditProject, Client
    from app.models.audit_material import Voucher
    from app.models.audit_workpaper import Workpaper
    from app.models.system import SysOperationLog

    if template == "inventory_product":
        stmt = select(InventoryProduct)
        if filters.get("project_id"):
            stmt = stmt.where(InventoryProduct.project_id == filters["project_id"])
        result = await db.execute(stmt)
        return [_obj_to_dict(r) for r in result.scalars().all()]

    elif template == "inventory_ledger":
        stmt = select(InventoryLedger)
        if filters.get("period"):
            stmt = stmt.where(InventoryLedger.period == filters["period"])
        if filters.get("project_id"):
            stmt = stmt.where(InventoryLedger.project_id == filters["project_id"])
        result = await db.execute(stmt)
        return [_obj_to_dict(r) for r in result.scalars().all()]

    elif template == "audit_project":
        stmt = select(AuditProject)
        if filters.get("status"):
            stmt = stmt.where(AuditProject.status == filters["status"])
        result = await db.execute(stmt)
        rows = []
        for r in result.scalars().all():
            d = _obj_to_dict(r)
            # 关联查询客户名
            if r.client_id:
                client_stmt = select(Client).where(Client.id == r.client_id)
                client_result = await db.execute(client_stmt)
                client = client_result.scalar_one_or_none()
                d["client_name"] = client.client_name if client else ""
            rows.append(d)
        return rows

    elif template == "voucher_list":
        stmt = select(Voucher)
        if filters.get("project_id"):
            stmt = stmt.where(Voucher.project_id == filters["project_id"])
        if filters.get("ledger_id"):
            stmt = stmt.where(Voucher.ledger_id == filters["ledger_id"])
        result = await db.execute(stmt)
        return [_obj_to_dict(r) for r in result.scalars().all()]

    elif template == "workpaper_list":
        stmt = select(Workpaper)
        if filters.get("project_id"):
            stmt = stmt.where(Workpaper.project_id == filters["project_id"])
        result = await db.execute(stmt)
        return [_obj_to_dict(r) for r in result.scalars().all()]

    elif template == "operation_log":
        stmt = select(SysOperationLog).order_by(SysOperationLog.id.desc())
        if filters.get("operator"):
            stmt = stmt.where(SysOperationLog.operator.contains(filters["operator"]))
        if filters.get("op_type"):
            stmt = stmt.where(SysOperationLog.op_type == filters["op_type"])
        if filters.get("date_start"):
            stmt = stmt.where(SysOperationLog.created_at >= filters["date_start"])
        if filters.get("date_end"):
            stmt = stmt.where(SysOperationLog.created_at <= filters["date_end"])
        result = await db.execute(stmt)
        return [_obj_to_dict(r) for r in result.scalars().all()]

    else:
        return []


def _obj_to_dict(obj) -> dict:
    """ORM对象转字典，安全处理datetime"""
    from datetime import datetime
    result = {}
    for column in obj.__table__.columns:
        value = getattr(obj, column.name)
        if isinstance(value, datetime):
            value = value.strftime("%Y-%m-%d %H:%M:%S")
        result[column.name] = value
    return result


def _get_timestamp() -> str:
    """获取时间戳字符串"""
    from datetime import datetime
    return datetime.now().strftime("%Y%m%d%H%M%S")
