"""
智审慧计 - 工作台聚合统计API
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session, get_ai_session
from app.core.response import success_response
from app.core.security import get_current_user
from app.models.audit_project import AuditProject
from app.models.audit_workpaper import Workpaper
from app.models.audit_rectification import Misstatement
from app.models.alert import AlertRecord
from app.models.ai_analysis import AITask

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取工作台统计数据"""
    firm_id = current_user.get("firm_id", 1)

    # 项目统计
    project_total = await db.scalar(
        select(func.count(AuditProject.id)).where(
            AuditProject.firm_id == firm_id,
            AuditProject.status == 1,
        )
    )
    project_active = await db.scalar(
        select(func.count(AuditProject.id)).where(
            AuditProject.firm_id == firm_id,
            AuditProject.project_status == 2,  # 进行中
            AuditProject.status == 1,
        )
    )
    project_completed = await db.scalar(
        select(func.count(AuditProject.id)).where(
            AuditProject.firm_id == firm_id,
            AuditProject.project_status == 4,  # 已完成
            AuditProject.status == 1,
        )
    )

    # 底稿统计
    workpaper_total = await db.scalar(
        select(func.count(Workpaper.id)).where(
            Workpaper.firm_id == firm_id,
            Workpaper.status == 1,
        )
    )
    workpaper_pending = await db.scalar(
        select(func.count(Workpaper.id)).where(
            Workpaper.firm_id == firm_id,
            Workpaper.wp_status == "pending",
            Workpaper.status == 1,
        )
    )

    # 错报统计
    misstatement_open = await db.scalar(
        select(func.count(Misstatement.id)).where(
            Misstatement.firm_id == firm_id,
            Misstatement.rectification_status == "open",
            Misstatement.status == 1,
        )
    )
    misstatement_total = await db.scalar(
        select(func.count(Misstatement.id)).where(
            Misstatement.firm_id == firm_id,
            Misstatement.status == 1,
        )
    )

    # 告警统计
    alert_active = await db.scalar(
        select(func.count(AlertRecord.id)).where(
            AlertRecord.firm_id == firm_id,
            AlertRecord.status == 1,  # 未处理
        )
    )

    # 计算完成率
    completion_rate = 0.0
    if project_total and project_total > 0:
        completion_rate = round((project_completed or 0) / project_total * 100, 1)

    return success_response(data={
        "project_total": project_total or 0,
        "project_active": project_active or 0,
        "project_completed": project_completed or 0,
        "workpaper_total": workpaper_total or 0,
        "workpaper_pending": workpaper_pending or 0,
        "misstatement_open": misstatement_open or 0,
        "misstatement_total": misstatement_total or 0,
        "alert_active": alert_active or 0,
        "completion_rate": completion_rate,
    })


@router.get("/recent-projects")
async def get_recent_projects(
    limit: int = 5,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取最近项目"""
    firm_id = current_user.get("firm_id", 1)

    result = await db.execute(
        select(AuditProject).where(
            AuditProject.firm_id == firm_id,
            AuditProject.status == 1,
        ).order_by(AuditProject.updated_at.desc()).limit(limit)
    )
    projects = result.scalars().all()

    status_map = {1: "计划中", 2: "进行中", 3: "复核中", 4: "已完成", 5: "已归档"}
    return success_response(data=[
        {
            "id": p.id,
            "project_code": p.project_code,
            "project_name": p.project_name,
            "project_status": p.project_status,
            "status_text": status_map.get(p.project_status, "未知"),
            "planned_end_date": p.planned_end_date,
            "updated_at": str(p.updated_at) if p.updated_at else None,
        }
        for p in projects
    ])


@router.get("/risk-distribution")
async def get_risk_distribution(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取风险分布数据"""
    firm_id = current_user.get("firm_id", 1)

    # 按错报类型统计
    result = await db.execute(
        select(
            Misstatement.misstatement_type,
            func.count(Misstatement.id).label("count"),
        ).where(
            Misstatement.firm_id == firm_id,
            Misstatement.status == 1,
        ).group_by(Misstatement.misstatement_type)
    )
    type_stats = {row[0]: row[1] for row in result.all()}

    # 按整改状态统计
    result = await db.execute(
        select(
            Misstatement.rectification_status,
            func.count(Misstatement.id).label("count"),
        ).where(
            Misstatement.firm_id == firm_id,
            Misstatement.status == 1,
        ).group_by(Misstatement.rectification_status)
    )
    status_stats = {row[0]: row[1] for row in result.all()}

    return success_response(data={
        "by_type": type_stats,
        "by_status": status_stats,
    })


@router.get("/pending-items")
async def get_pending_items(
    limit: int = 5,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取待办事项"""
    firm_id = current_user.get("firm_id", 1)

    # 待整改错报
    result = await db.execute(
        select(Misstatement).where(
            Misstatement.firm_id == firm_id,
            Misstatement.rectification_status.in_(["open", "in_progress"]),
            Misstatement.status == 1,
        ).order_by(Misstatement.rectification_deadline.asc()).limit(limit)
    )
    misstatements = result.scalars().all()

    # 待复核底稿
    result = await db.execute(
        select(Workpaper).where(
            Workpaper.firm_id == firm_id,
            Workpaper.wp_status == "pending",
            Workpaper.status == 1,
        ).order_by(Workpaper.submitted_at.desc()).limit(limit)
    )
    workpapers = result.scalars().all()

    items = []
    for m in misstatements:
        items.append({
            "type": "misstatement",
            "id": m.id,
            "title": f"错报整改: {m.misstatement_code}",
            "description": m.description[:100] if m.description else "",
            "deadline": m.rectification_deadline,
            "priority": "high" if m.misstatement_type == "material" else "medium",
        })

    for w in workpapers:
        items.append({
            "type": "workpaper",
            "id": w.id,
            "title": f"底稿复核: {w.workpaper_name}",
            "description": f"编号: {w.workpaper_code}",
            "deadline": None,
            "priority": "medium",
        })

    return success_response(data=items)


@router.get("/ai-activities")
async def get_ai_activities(
    limit: int = 5,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取AI分析动态"""
    firm_id = current_user.get("firm_id", 1)

    result = await db.execute(
        select(AITask).where(
            AITask.firm_id == firm_id,
        ).order_by(AITask.id.desc()).limit(limit)
    )
    tasks = result.scalars().all()

    status_map = {0: "待执行", 1: "执行中", 2: "已完成", 3: "失败", 4: "已取消"}
    return success_response(data=[
        {
            "id": t.id,
            "task_name": t.task_name,
            "task_type": t.task_type,
            "status": t.task_status,
            "status_text": status_map.get(t.task_status, "未知"),
            "result_summary": t.result_summary,
            "created_at": str(t.created_at) if t.created_at else None,
        }
        for t in tasks
    ])
