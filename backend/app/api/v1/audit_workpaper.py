"""
智审慧计 - 审计底稿管控模块路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.schemas.audit_workpaper import (
    WorkpaperCreate, WorkpaperUpdate, WorkpaperResponse,
    WorkpaperTemplateCreate, WorkpaperTemplateUpdate, WorkpaperTemplateResponse,
    WorkpaperReviewAction,
    WorkpaperVersionResponse, WorkpaperReviewLogResponse,
)
from app.services.audit_workpaper import WorkpaperService, WorkpaperTemplateService

router = APIRouter()

# 服务实例
wp_service = WorkpaperService()
tpl_service = WorkpaperTemplateService()


# ==================== 底稿模板管理 ====================

@router.get("/templates", summary="底稿模板列表")
async def list_templates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    template_type: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取底稿模板列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await tpl_service.get_list(db, firm_id, page=page, page_size=page_size)
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/templates/{template_id}", summary="模板详情")
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取模板详情"""
    tpl = await tpl_service.get_by_id(db, template_id)
    if not tpl:
        raise AuditException(message="模板不存在", code=404)
    return success_response(data=tpl.to_dict())


@router.post("/templates", summary="创建模板")
async def create_template(
    data: WorkpaperTemplateCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建底稿模板"""
    firm_id = current_user.get("firm_id", 1)
    user_id = int(current_user.get("user_id", 0))
    tpl = await tpl_service.create(db, firm_id, user_id, data)
    return success_response(data=tpl.to_dict(), message="模板创建成功")


@router.put("/templates/{template_id}", summary="更新模板")
async def update_template(
    template_id: int,
    data: WorkpaperTemplateUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新底稿模板"""
    tpl = await tpl_service.update(db, template_id, data)
    if not tpl:
        raise AuditException(message="模板不存在", code=404)
    return success_response(data=tpl.to_dict(), message="模板更新成功")


@router.delete("/templates/{template_id}", summary="删除模板")
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """删除底稿模板"""
    success = await tpl_service.delete(db, template_id)
    if not success:
        raise AuditException(message="模板不存在", code=404)
    return success_response(message="模板删除成功")


# ==================== 工作底稿管理 ====================

@router.get("/workpapers", summary="底稿列表")
async def list_workpapers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    workpaper_type: Optional[int] = None,
    status: Optional[int] = None,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取工作底稿列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await wp_service.get_list(
        db, firm_id, project_id=project_id, page=page, page_size=page_size
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/workpapers/stats", summary="底稿统计")
async def get_workpaper_stats(
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取底稿统计信息"""
    firm_id = current_user.get("firm_id", 1)
    stats = await wp_service.get_stats(db, firm_id, project_id)
    return success_response(data=stats)


@router.get("/workpapers/{workpaper_id}", summary="底稿详情")
async def get_workpaper(
    workpaper_id: int,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取底稿详情"""
    wp = await wp_service.get_by_id(db, workpaper_id)
    if not wp:
        raise AuditException(message="底稿不存在", code=404)
    return success_response(data=wp.to_dict())


@router.post("/workpapers", summary="创建底稿")
async def create_workpaper(
    data: WorkpaperCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["workpaper:edit"])),
):
    """创建工作底稿(可基于模板)"""
    firm_id = current_user.get("firm_id", 1)
    user_id = int(current_user.get("user_id", 0))
    wp = await wp_service.create(db, firm_id, user_id, data)
    return success_response(data=wp.to_dict(), message="底稿创建成功")


@router.put("/workpapers/{workpaper_id}", summary="更新底稿")
async def update_workpaper(
    workpaper_id: int,
    data: WorkpaperUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["workpaper:edit"])),
):
    """更新工作底稿"""
    user_id = int(current_user.get("user_id", 0))
    wp = await wp_service.update(db, workpaper_id, user_id, data)
    if not wp:
        raise AuditException(message="底稿不存在或当前状态不可编辑", code=400)
    return success_response(data=wp.to_dict(), message="底稿更新成功")


@router.delete("/workpapers/{workpaper_id}", summary="删除底稿")
async def delete_workpaper(
    workpaper_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["workpaper:edit"])),
):
    """删除工作底稿(仅草稿状态可删除)"""
    success = await wp_service.delete(db, workpaper_id)
    if not success:
        raise AuditException(message="底稿不存在或当前状态不可删除", code=400)
    return success_response(message="底稿删除成功")


# ==================== 底稿复核管理 ====================

@router.post("/workpapers/{workpaper_id}/review", summary="底稿复核操作")
async def review_workpaper(
    workpaper_id: int,
    data: WorkpaperReviewAction,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["workpaper:review"])),
):
    """底稿复核操作(提交/批准/驳回/退回)"""
    user_id = int(current_user.get("user_id", 0))
    wp = await wp_service.review_action(db, workpaper_id, user_id, data)
    if not wp:
        raise AuditException(message="操作失败，底稿不存在或状态不正确", code=400)
    action_msg = {
        "submit": "底稿已提交复核",
        "approve": "底稿已批准",
        "reject": "底稿已驳回",
        "return": "底稿已退回修改",
    }
    return success_response(data=wp.to_dict(), message=action_msg.get(data.action, "操作成功"))


@router.get("/workpapers/{workpaper_id}/reviews", summary="复核记录")
async def list_reviews(
    workpaper_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取底稿复核记录"""
    logs = await wp_service.get_review_logs(db, workpaper_id)
    return success_response(data=[log.to_dict() for log in logs])


@router.post("/workpapers/{workpaper_id}/ai-review", summary="AI复核底稿")
async def ai_review_workpaper(
    workpaper_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI进行底稿复核"""
    # TODO: 调用AI网关进行底稿AI复核
    return success_response(data={"ai_review_result": "AI复核结果"})


# ==================== 底稿版本管理 ====================

@router.get("/workpapers/{workpaper_id}/versions", summary="版本历史")
async def list_versions(
    workpaper_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取底稿版本历史"""
    versions = await wp_service.get_versions(db, workpaper_id)
    return success_response(data=[v.to_dict() for v in versions])


@router.get("/workpapers/{workpaper_id}/versions/{version_no}", summary="版本详情")
async def get_version(
    workpaper_id: int,
    version_no: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取指定版本的底稿内容"""
    versions = await wp_service.get_versions(db, workpaper_id)
    version = next((v for v in versions if v.version_no == version_no), None)
    if not version:
        raise AuditException(message="版本不存在", code=404)
    return success_response(data=version.to_dict())


@router.post("/workpapers/{workpaper_id}/generate", summary="AI生成底稿")
async def generate_workpaper(
    workpaper_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI自动生成底稿内容"""
    # TODO: 调用AI网关生成底稿
    return success_response(data={"generated_content": "AI生成的底稿内容"})
