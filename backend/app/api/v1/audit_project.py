"""
智审慧计 - 审计项目全生命周期模块路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.schemas.audit_project import (
    ClientCreate,
    ClientUpdate,
    ClientResponse,
    AuditProjectCreate,
    AuditProjectUpdate,
    AuditProjectResponse,
    RiskAssessmentCreate,
    RiskAssessmentUpdate,
)
from app.services.audit_project import (
    ClientService,
    AuditProjectService,
    RiskAssessmentService,
)

router = APIRouter()

# 服务实例
client_service = ClientService()
project_service = AuditProjectService()
risk_service = RiskAssessmentService()


# ==================== 被审计单位(客户)管理 ====================

@router.get("/clients", summary="客户列表")
async def list_clients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    risk_rating: Optional[int] = None,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取被审计单位列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await client_service.get_list(
        db, firm_id, page=page, page_size=page_size, keyword=keyword
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/clients/{client_id}", summary="客户详情")
async def get_client(
    client_id: int,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取客户详情"""
    client = await client_service.get_by_id(db, client_id)
    if not client:
        raise AuditException(message="客户不存在", code=404)
    return success_response(data=client.to_dict())


@router.post("/clients", summary="创建客户")
async def create_client(
    data: ClientCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建被审计单位"""
    firm_id = current_user.get("firm_id", 1)
    client = await client_service.create(db, firm_id, data)
    return success_response(data=client.to_dict(), message="客户创建成功")


@router.put("/clients/{client_id}", summary="更新客户")
async def update_client(
    client_id: int,
    data: ClientUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新客户信息"""
    client = await client_service.update(db, client_id, data)
    if not client:
        raise AuditException(message="客户不存在", code=404)
    return success_response(data=client.to_dict(), message="客户更新成功")


@router.delete("/clients/{client_id}", summary="删除客户")
async def delete_client(
    client_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """删除客户(软删除)"""
    success = await client_service.delete(db, client_id)
    if not success:
        raise AuditException(message="客户不存在", code=404)
    return success_response(message="客户删除成功")


# ==================== 审计项目管理 ====================

@router.get("/projects", summary="项目列表")
async def list_projects(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    project_status: Optional[int] = None,
    project_type: Optional[int] = None,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取审计项目列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await project_service.get_list(
        db, firm_id, page=page, page_size=page_size,
        keyword=keyword, project_status=project_status
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/projects/{project_id}", summary="项目详情")
async def get_project(
    project_id: int,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取项目详情"""
    project = await project_service.get_by_id(db, project_id)
    if not project:
        raise AuditException(message="项目不存在", code=404)
    return success_response(data=project.to_dict())


@router.post("/projects", summary="创建项目")
async def create_project(
    data: AuditProjectCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["project:create"])),
):
    """创建审计项目"""
    firm_id = current_user.get("firm_id", 1)
    user_id = int(current_user.get("user_id", 0))
    project = await project_service.create(db, firm_id, data, user_id)
    return success_response(data=project.to_dict(), message="项目创建成功")


@router.put("/projects/{project_id}", summary="更新项目")
async def update_project(
    project_id: int,
    data: AuditProjectUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["project:edit"])),
):
    """更新项目信息"""
    project = await project_service.update(db, project_id, data)
    if not project:
        raise AuditException(message="项目不存在", code=404)
    return success_response(data=project.to_dict(), message="项目更新成功")


@router.delete("/projects/{project_id}", summary="删除项目")
async def delete_project(
    project_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["project:edit"])),
):
    """删除项目(软删除)"""
    success = await project_service.delete(db, project_id)
    if not success:
        raise AuditException(message="项目不存在", code=404)
    return success_response(message="项目删除成功")


@router.post("/projects/{project_id}/status", summary="更新项目状态")
async def update_project_status(
    project_id: int,
    target_status: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新项目状态(推进项目流程)"""
    project = await project_service.change_status(db, project_id, target_status)
    if not project:
        raise AuditException(message="项目不存在或状态流转非法", code=400)
    return success_response(data=project.to_dict(), message="项目状态更新成功")


# ==================== 项目组成员管理 ====================

@router.get("/projects/{project_id}/members", summary="项目组成员")
async def list_project_members(
    project_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取项目组成员列表"""
    members = await project_service.get_members(db, project_id)
    return success_response(data=[m.to_dict() for m in members])


@router.post("/projects/{project_id}/members", summary="添加项目成员")
async def add_project_member(
    project_id: int,
    staff_id: int,
    project_role: int = Query(..., description="项目角色: 1-合伙人 2-项目经理 3-高级审计员 4-审计员 5-助理"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """添加项目组成员"""
    member = await project_service.add_member(db, project_id, staff_id, project_role)
    return success_response(data=member.to_dict(), message="成员添加成功")


@router.delete("/projects/{project_id}/members/{staff_id}", summary="移除项目成员")
async def remove_project_member(
    project_id: int,
    staff_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """移除项目组成员"""
    success = await project_service.remove_member(db, project_id, staff_id)
    if not success:
        raise AuditException(message="成员不存在", code=404)
    return success_response(message="成员移除成功")


# ==================== 风险评估管理 ====================

@router.get("/projects/{project_id}/risk-assessments", summary="风险评估列表")
async def list_risk_assessments(
    project_id: int,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取项目风险评估列表"""
    items, total = await risk_service.get_list(db, project_id)
    return success_response(data=[item.to_dict() for item in items])


@router.post("/projects/{project_id}/risk-assessments", summary="创建风险评估")
async def create_risk_assessment(
    project_id: int,
    data: RiskAssessmentCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["project:risk"])),
):
    """创建风险评估"""
    assessment = await risk_service.create(db, data)
    return success_response(data=assessment.to_dict(), message="风险评估创建成功")


@router.put("/risk-assessments/{assessment_id}", summary="更新风险评估")
async def update_risk_assessment(
    assessment_id: int,
    data: RiskAssessmentUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["project:risk"])),
):
    """更新风险评估"""
    assessment = await risk_service.update(db, assessment_id, data)
    if not assessment:
        raise AuditException(message="风险评估不存在", code=404)
    return success_response(data=assessment.to_dict(), message="风险评估更新成功")


@router.delete("/risk-assessments/{assessment_id}", summary="删除风险评估")
async def delete_risk_assessment(
    assessment_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["project:risk"])),
):
    """删除风险评估"""
    success = await risk_service.delete(db, assessment_id)
    if not success:
        raise AuditException(message="风险评估不存在", code=404)
    return success_response(message="风险评估删除成功")


@router.post("/risk-assessments/{assessment_id}/ai-analyze", summary="AI风险评估分析")
async def ai_analyze_risk(
    assessment_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI进行风险评估分析"""
    # TODO: 调用AI网关进行风险评估
    return success_response(data={"ai_result": "AI风险评估结果示例"})


# ==================== 项目进度跟踪 ====================

@router.get("/projects/{project_id}/progress", summary="项目进度")
async def get_project_progress(
    project_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取项目进度"""
    project = await project_service.get_by_id(db, project_id)
    if not project:
        raise AuditException(message="项目不存在", code=404)
    # 返回项目状态和基本信息作为进度
    return success_response(data={
        "project_id": project.id,
        "project_status": project.project_status,
        "planned_start_date": str(project.planned_start_date) if project.planned_start_date else None,
        "planned_end_date": str(project.planned_end_date) if project.planned_end_date else None,
        "actual_start_date": str(project.actual_start_date) if project.actual_start_date else None,
        "actual_end_date": str(project.actual_end_date) if project.actual_end_date else None,
    })
