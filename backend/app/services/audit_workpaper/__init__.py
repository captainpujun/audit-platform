"""
智审慧计 - 审计底稿 Service层
包含底稿工作流管理（草稿→提交→复核→归档）
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_workpaper import Workpaper, WorkpaperTemplate, WorkpaperVersion, WorkpaperReviewLog
from app.schemas.audit_workpaper import (
    WorkpaperCreate, WorkpaperUpdate, WorkpaperReviewAction,
    WorkpaperTemplateCreate, WorkpaperTemplateUpdate
)


class WorkpaperService:
    """底稿服务"""

    # 状态流转规则
    STATUS_FLOW = {
        "draft": ["pending"],                    # 草稿 → 待复核
        "pending": ["approved", "rejected"],     # 待复核 → 已通过/已退回
        "rejected": ["pending"],                 # 已退回 → 待复核（重新提交）
        "approved": ["archived"],                # 已通过 → 已归档
        "archived": []                           # 已归档（终态）
    }

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        project_id: Optional[int] = None,
        wp_status: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> tuple[List[Workpaper], int]:
        stmt = select(Workpaper).where(Workpaper.firm_id == firm_id, Workpaper.status == 1)
        if project_id:
            stmt = stmt.where(Workpaper.project_id == project_id)
        if wp_status:
            stmt = stmt.where(Workpaper.wp_status == wp_status)
        if keyword:
            stmt = stmt.where(
                (Workpaper.workpaper_name.contains(keyword)) |
                (Workpaper.workpaper_code.contains(keyword))
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(Workpaper.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, workpaper_id: int) -> Optional[Workpaper]:
        stmt = select(Workpaper).where(Workpaper.id == workpaper_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: WorkpaperCreate, author_id: int) -> Workpaper:
        """创建底稿"""
        # 自动生成底稿编号
        count_stmt = select(func.count()).select_from(Workpaper).where(Workpaper.project_id == data.project_id)
        count = (await db.execute(count_stmt)).scalar()
        workpaper_code = data.workpaper_code or f"WP-{str(count + 1).zfill(4)}"

        workpaper = Workpaper(
            firm_id=firm_id,
            workpaper_code=workpaper_code,
            wp_status="draft",
            version=1,
            author_id=author_id,
            **data.model_dump(exclude={"workpaper_code"})
        )
        db.add(workpaper)
        await db.flush()

        # 创建初始版本记录
        version = WorkpaperVersion(
            workpaper_id=workpaper.id,
            version_no=1,
            content=data.content,
            audit_procedures=data.audit_procedures,
            conclusion=data.conclusion,
            change_summary="初始创建",
            created_by=author_id
        )
        db.add(version)
        await db.flush()
        await db.refresh(workpaper)
        return workpaper

    async def update(self, db: AsyncSession, workpaper_id: int, data: WorkpaperUpdate, operator_id: int) -> Optional[Workpaper]:
        """更新底稿（自动创建版本快照）"""
        workpaper = await self.get_by_id(db, workpaper_id)
        if not workpaper:
            return None
        if workpaper.wp_status not in ("draft", "rejected"):
            raise ValueError("仅草稿和退回状态的底稿可以编辑")

        # 保存旧版本快照
        old_version = WorkpaperVersion(
            workpaper_id=workpaper.id,
            version_no=workpaper.version,
            content=workpaper.content,
            audit_procedures=workpaper.audit_procedures,
            conclusion=workpaper.conclusion,
            change_summary=f"版本{workpaper.version}保存",
            created_by=operator_id
        )
        db.add(old_version)

        # 更新底稿
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(workpaper, field, value)
        workpaper.version += 1
        await db.flush()
        await db.refresh(workpaper)
        return workpaper

    async def review_action(self, db: AsyncSession, workpaper_id: int, action: WorkpaperReviewAction, reviewer_id: int) -> Optional[Workpaper]:
        """底稿复核操作"""
        workpaper = await self.get_by_id(db, workpaper_id)
        if not workpaper:
            return None

        # 验证状态流转合法性
        if action.action not in self.STATUS_FLOW.get(workpaper.wp_status, []):
            raise ValueError(f"不允许从状态 {workpaper.wp_status} 执行 {action.action} 操作")

        # 更新状态
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if action.action == "submit":
            workpaper.wp_status = "pending"
            workpaper.submitted_at = now
            workpaper.reviewer_id = reviewer_id
        elif action.action == "approve":
            workpaper.wp_status = "approved"
            workpaper.approved_at = now
            workpaper.reviewed_at = now
        elif action.action == "reject":
            workpaper.wp_status = "rejected"
            workpaper.reviewed_at = now
        elif action.action == "return":
            workpaper.wp_status = "draft"

        workpaper.review_comment = action.comment
        await db.flush()

        # 记录复核日志
        log = WorkpaperReviewLog(
            workpaper_id=workpaper_id,
            action=action.action,
            reviewer_id=reviewer_id,
            comment=action.comment
        )
        db.add(log)
        await db.flush()
        await db.refresh(workpaper)
        return workpaper

    async def delete(self, db: AsyncSession, workpaper_id: int) -> bool:
        workpaper = await self.get_by_id(db, workpaper_id)
        if not workpaper:
            return False
        if workpaper.wp_status not in ("draft",):
            raise ValueError("仅草稿状态的底稿可以删除")
        workpaper.status = 0
        await db.flush()
        return True

    async def get_versions(self, db: AsyncSession, workpaper_id: int) -> List[WorkpaperVersion]:
        """获取底稿版本历史"""
        stmt = (
            select(WorkpaperVersion)
            .where(WorkpaperVersion.workpaper_id == workpaper_id, WorkpaperVersion.status == 1)
            .order_by(WorkpaperVersion.version_no.desc())
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get_review_logs(self, db: AsyncSession, workpaper_id: int) -> List[WorkpaperReviewLog]:
        """获取复核日志"""
        stmt = (
            select(WorkpaperReviewLog)
            .where(WorkpaperReviewLog.workpaper_id == workpaper_id)
            .order_by(WorkpaperReviewLog.id.desc())
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get_stats(self, db: AsyncSession, firm_id: int, project_id: Optional[int] = None) -> dict:
        """获取底稿统计"""
        base = select(Workpaper).where(Workpaper.firm_id == firm_id, Workpaper.status == 1)
        if project_id:
            base = base.where(Workpaper.project_id == project_id)

        stats = {}
        for status_val in ["draft", "pending", "approved", "rejected", "archived"]:
            stmt = select(func.count()).select_from(base.where(Workpaper.wp_status == status_val).subquery())
            stats[status_val] = (await db.execute(stmt)).scalar()

        stats["total"] = sum(stats.values())
        return stats


class WorkpaperTemplateService:
    """底稿模板服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        category: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> List[WorkpaperTemplate]:
        stmt = select(WorkpaperTemplate).where(
            WorkpaperTemplate.firm_id == firm_id,
            WorkpaperTemplate.status == 1
        )
        if category:
            stmt = stmt.where(WorkpaperTemplate.category == category)
        if keyword:
            stmt = stmt.where(WorkpaperTemplate.template_name.contains(keyword))

        stmt = stmt.order_by(WorkpaperTemplate.sort_order, WorkpaperTemplate.id)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, db: AsyncSession, template_id: int) -> Optional[WorkpaperTemplate]:
        stmt = select(WorkpaperTemplate).where(WorkpaperTemplate.id == template_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: WorkpaperTemplateCreate, created_by: int) -> WorkpaperTemplate:
        template = WorkpaperTemplate(firm_id=firm_id, created_by=created_by, **data.model_dump())
        db.add(template)
        await db.flush()
        await db.refresh(template)
        return template

    async def update(self, db: AsyncSession, template_id: int, data: WorkpaperTemplateUpdate) -> Optional[WorkpaperTemplate]:
        template = await self.get_by_id(db, template_id)
        if not template:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(template, field, value)
        await db.flush()
        await db.refresh(template)
        return template

    async def delete(self, db: AsyncSession, template_id: int) -> bool:
        template = await self.get_by_id(db, template_id)
        if not template:
            return False
        template.status = 0
        await db.flush()
        return True


# 服务实例
workpaper_service = WorkpaperService()
workpaper_template_service = WorkpaperTemplateService()
