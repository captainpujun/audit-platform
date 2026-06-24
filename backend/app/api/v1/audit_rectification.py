"""
智审慧计 - 审计错报整改台账模块路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.schemas.audit_rectification import (
    MisstatementCreate, MisstatementUpdate, MisstatementResponse,
    TrackingCreate, TrackingResponse,
    RectificationStats,
)
from app.services.audit_rectification import MisstatementService, TrackingService

router = APIRouter()

# 服务实例
misstatement_service = MisstatementService()
tracking_service = TrackingService()


# ==================== 审计错报管理 ====================

@router.get("/misstatements", summary="错报列表")
async def list_misstatements(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    risk_level: Optional[int] = None,
    status: Optional[int] = None,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取审计错报列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await misstatement_service.get_list(
        db, firm_id, project_id=project_id, page=page, page_size=page_size
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/misstatements/stats", summary="错报统计")
async def get_misstatement_stats(
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取错报统计信息"""
    firm_id = current_user.get("firm_id", 1)
    stats = await misstatement_service.get_stats(db, firm_id, project_id)
    return success_response(data=stats)


@router.get("/misstatements/{misstatement_id}", summary="错报详情")
async def get_misstatement(
    misstatement_id: int,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取错报详情"""
    ms = await misstatement_service.get_by_id(db, misstatement_id)
    if not ms:
        raise AuditException(message="错报记录不存在", code=404)
    return success_response(data=ms.to_dict())


@router.post("/misstatements", summary="录入错报")
async def create_misstatement(
    data: MisstatementCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["rectification:create"])),
):
    """录入审计错报"""
    firm_id = current_user.get("firm_id", 1)
    user_id = int(current_user.get("user_id", 0))
    ms = await misstatement_service.create(db, firm_id, user_id, data)
    return success_response(data=ms.to_dict(), message="错报录入成功")


@router.put("/misstatements/{misstatement_id}", summary="更新错报")
async def update_misstatement(
    misstatement_id: int,
    data: MisstatementUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新错报信息"""
    ms = await misstatement_service.update(db, misstatement_id, data)
    if not ms:
        raise AuditException(message="错报记录不存在", code=404)
    return success_response(data=ms.to_dict(), message="错报更新成功")


@router.delete("/misstatements/{misstatement_id}", summary="删除错报")
async def delete_misstatement(
    misstatement_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["rectification:create"])),
):
    """删除错报记录(软删除)"""
    success = await misstatement_service.delete(db, misstatement_id)
    if not success:
        raise AuditException(message="错报记录不存在", code=404)
    return success_response(message="错报删除成功")


@router.post("/misstatements/{misstatement_id}/status", summary="更新错报状态")
async def update_misstatement_status(
    misstatement_id: int,
    target_status: str = Query(..., description="目标状态: open/in_progress/resolved/closed"),
    verify_comment: Optional[str] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新错报整改状态"""
    user_id = int(current_user.get("user_id", 0))
    ms = await misstatement_service.change_status(
        db, misstatement_id, target_status, user_id, verify_comment
    )
    if not ms:
        raise AuditException(message="状态流转失败，记录不存在或状态转换非法", code=400)
    return success_response(data=ms.to_dict(), message="错报状态更新成功")


@router.post("/misstatements/{misstatement_id}/ai-analyze", summary="AI错报分析")
async def ai_analyze_misstatement(
    misstatement_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI分析错报"""
    # TODO: 调用AI网关进行错报分析
    return success_response(data={"ai_analysis": "AI错报分析结果"})


# ==================== 整改跟踪管理 ====================

@router.get("/tracking", summary="整改跟踪列表")
async def list_tracking(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    misstatement_id: Optional[int] = None,
    rectification_status: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取整改跟踪列表"""
    # 如果指定了misstatement_id，返回该错报的跟踪记录
    if misstatement_id:
        records = await tracking_service.get_by_misstatement(db, misstatement_id)
        return success_response(data=[r.to_dict() for r in records])
    return success_response(data=[])


@router.post("/tracking", summary="创建整改记录")
async def create_tracking(
    data: TrackingCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建整改跟踪记录"""
    user_id = int(current_user.get("user_id", 0))
    record = await tracking_service.create(db, user_id, data)
    return success_response(data=record.to_dict(), message="整改记录创建成功")


# ==================== 管理建议书 ====================

@router.get("/management-letters", summary="管理建议书列表")
async def list_management_letters(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取管理建议书列表"""
    # TODO: 管理建议书独立模型暂未实现，返回空列表
    return page_response(data=[], total=0, page=page, page_size=page_size)


@router.post("/management-letters", summary="创建管理建议书")
async def create_management_letter(
    project_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建管理建议书"""
    # TODO: 管理建议书独立模型暂未实现
    return success_response(message="管理建议书功能开发中")


@router.post("/management-letters/generate", summary="AI生成管理建议书")
async def generate_management_letter(
    project_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI生成管理建议书"""
    # TODO: 调用AI网关生成管理建议书
    return success_response(data={"generated_content": "AI生成的管理建议书内容"})


# ==================== 统计报表 ====================

@router.get("/statistics/overview", summary="错报统计概览")
async def get_statistics_overview(
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取错报统计概览"""
    firm_id = current_user.get("firm_id", 1)
    stats = await misstatement_service.get_stats(db, firm_id, project_id)
    return success_response(data=stats)
