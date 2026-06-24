"""
智审慧计 - 错报整改 Service层
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_rectification import Misstatement, RectificationTracking
from app.schemas.audit_rectification import (
    MisstatementCreate, MisstatementUpdate,
    TrackingCreate, RectificationStats
)


class MisstatementService:
    """错报服务"""

    STATUS_FLOW = {
        "open": ["in_progress"],
        "in_progress": ["resolved", "open"],
        "resolved": ["closed", "in_progress"],
        "closed": []
    }

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        project_id: Optional[int] = None,
        misstatement_type: Optional[str] = None,
        rectification_status: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> tuple[List[Misstatement], int]:
        stmt = select(Misstatement).where(Misstatement.firm_id == firm_id, Misstatement.status == 1)
        if project_id:
            stmt = stmt.where(Misstatement.project_id == project_id)
        if misstatement_type:
            stmt = stmt.where(Misstatement.misstatement_type == misstatement_type)
        if rectification_status:
            stmt = stmt.where(Misstatement.rectification_status == rectification_status)
        if keyword:
            stmt = stmt.where(
                (Misstatement.description.contains(keyword)) |
                (Misstatement.misstatement_code.contains(keyword))
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(Misstatement.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, misstatement_id: int) -> Optional[Misstatement]:
        stmt = select(Misstatement).where(Misstatement.id == misstatement_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: MisstatementCreate, discovered_by: int) -> Misstatement:
        """创建错报（自动生成编号）"""
        count_stmt = select(func.count()).select_from(Misstatement).where(
            Misstatement.project_id == data.project_id
        )
        count = (await db.execute(count_stmt)).scalar()
        misstatement_code = f"MIS-{str(count + 1).zfill(4)}"

        misstatement = Misstatement(
            firm_id=firm_id,
            misstatement_code=misstatement_code,
            discovered_by=discovered_by,
            **data.model_dump()
        )
        db.add(misstatement)
        await db.flush()

        # 创建初始跟踪记录
        tracking = RectificationTracking(
            misstatement_id=misstatement.id,
            action="create",
            action_by=discovered_by,
            content=f"发现{data.misstatement_type}类错报：{data.description[:100]}"
        )
        db.add(tracking)
        await db.flush()
        await db.refresh(misstatement)
        return misstatement

    async def update(self, db: AsyncSession, misstatement_id: int, data: MisstatementUpdate) -> Optional[Misstatement]:
        misstatement = await self.get_by_id(db, misstatement_id)
        if not misstatement:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(misstatement, field, value)
        await db.flush()
        await db.refresh(misstatement)
        return misstatement

    async def change_status(self, db: AsyncSession, misstatement_id: int, new_status: str, operator_id: int, content: str = "") -> Optional[Misstatement]:
        """变更整改状态"""
        misstatement = await self.get_by_id(db, misstatement_id)
        if not misstatement:
            return None

        current = misstatement.rectification_status
        if new_status not in self.STATUS_FLOW.get(current, []):
            raise ValueError(f"不允许从状态 {current} 变更为 {new_status}")

        misstatement.rectification_status = new_status

        # 如果标记为已整改，记录验证信息
        if new_status == "resolved":
            misstatement.verified_by = operator_id
            misstatement.verified_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        await db.flush()

        # 创建跟踪记录
        tracking = RectificationTracking(
            misstatement_id=misstatement_id,
            action="progress" if new_status == "in_progress" else "verify" if new_status == "resolved" else "close",
            action_by=operator_id,
            content=content or f"状态变更为：{new_status}"
        )
        db.add(tracking)
        await db.flush()
        await db.refresh(misstatement)
        return misstatement

    async def delete(self, db: AsyncSession, misstatement_id: int) -> bool:
        misstatement = await self.get_by_id(db, misstatement_id)
        if not misstatement:
            return False
        misstatement.status = 0
        await db.flush()
        return True

    async def get_stats(self, db: AsyncSession, firm_id: int, project_id: Optional[int] = None) -> RectificationStats:
        """获取整改统计"""
        base = select(Misstatement).where(Misstatement.firm_id == firm_id, Misstatement.status == 1)
        if project_id:
            base = base.where(Misstatement.project_id == project_id)

        total = (await db.execute(select(func.count()).select_from(base.subquery()))).scalar()

        stats = RectificationStats(total=total)
        for status_val in ["open", "in_progress", "resolved", "closed"]:
            stmt = select(func.count()).select_from(
                base.where(Misstatement.rectification_status == status_val).subquery()
            )
            count = (await db.execute(stmt)).scalar()
            setattr(stats, f"{status_val}_count" if status_val != "open" else "open_count", count)

        if total > 0:
            stats.resolution_rate = round((stats.resolved_count + stats.closed_count) / total * 100, 1)

        # 统计逾期
        today = datetime.now().strftime("%Y-%m-%d")
        overdue_stmt = select(func.count()).select_from(
            base.where(
                Misstatement.rectification_deadline < today,
                Misstatement.rectification_status.in_(["open", "in_progress"])
            ).subquery()
        )
        stats.overdue_count = (await db.execute(overdue_stmt)).scalar()

        return stats


class TrackingService:
    """整改跟踪服务"""

    async def create(self, db: AsyncSession, data: TrackingCreate, action_by: int) -> RectificationTracking:
        """创建跟踪记录"""
        tracking = RectificationTracking(
            action_by=action_by,
            **data.model_dump()
        )
        db.add(tracking)
        await db.flush()
        await db.refresh(tracking)
        return tracking

    async def get_by_misstatement(self, db: AsyncSession, misstatement_id: int) -> List[RectificationTracking]:
        """获取错报的跟踪记录"""
        stmt = (
            select(RectificationTracking)
            .where(RectificationTracking.misstatement_id == misstatement_id, RectificationTracking.status == 1)
            .order_by(RectificationTracking.id.desc())
        )
        result = await db.execute(stmt)
        return result.scalars().all()


# 服务实例
misstatement_service = MisstatementService()
tracking_service = TrackingService()
