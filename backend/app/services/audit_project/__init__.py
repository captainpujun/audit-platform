"""
智审慧计 - 审计项目 Service层
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_project import Client, AuditProject, ProjectMember, RiskAssessment
from app.schemas.audit_project import (
    ClientCreate, ClientUpdate,
    AuditProjectCreate, AuditProjectUpdate,
    RiskAssessmentCreate, RiskAssessmentUpdate
)


class ClientService:
    """客户(被审计单位)服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        keyword: Optional[str] = None
    ) -> tuple[List[Client], int]:
        """获取客户列表"""
        stmt = select(Client).where(Client.firm_id == firm_id, Client.status == 1)

        if keyword:
            stmt = stmt.where(
                (Client.client_name.contains(keyword)) |
                (Client.unified_credit_code.contains(keyword))
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(Client.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, client_id: int) -> Optional[Client]:
        stmt = select(Client).where(Client.id == client_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: ClientCreate) -> Client:
        client = Client(firm_id=firm_id, **data.model_dump())
        db.add(client)
        await db.flush()
        await db.refresh(client)
        return client

    async def update(self, db: AsyncSession, client_id: int, data: ClientUpdate) -> Optional[Client]:
        client = await self.get_by_id(db, client_id)
        if not client:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(client, field, value)
        await db.flush()
        await db.refresh(client)
        return client

    async def delete(self, db: AsyncSession, client_id: int) -> bool:
        client = await self.get_by_id(db, client_id)
        if not client:
            return False
        client.status = 0
        await db.flush()
        return True


class AuditProjectService:
    """审计项目服务"""

    # 项目状态流转: planning → in_progress → review → completed → archived
    STATUS_FLOW = {
        1: [2],          # 计划中 → 进行中
        2: [3, 5],       # 进行中 → 复核中, 已归档
        3: [2, 4],       # 复核中 → 进行中(退回), 已完成
        4: [5],          # 已完成 → 已归档
        5: []            # 已归档（终态）
    }

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        keyword: Optional[str] = None,
        project_status: Optional[int] = None,
        project_type: Optional[int] = None
    ) -> tuple[List[AuditProject], int]:
        """获取项目列表"""
        stmt = select(AuditProject).where(AuditProject.firm_id == firm_id, AuditProject.status == 1)

        if keyword:
            stmt = stmt.where(
                (AuditProject.project_name.contains(keyword)) |
                (AuditProject.project_code.contains(keyword))
            )
        if project_status:
            stmt = stmt.where(AuditProject.project_status == project_status)
        if project_type:
            stmt = stmt.where(AuditProject.project_type == project_type)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(AuditProject.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, project_id: int) -> Optional[AuditProject]:
        stmt = select(AuditProject).where(AuditProject.id == project_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: AuditProjectCreate, created_by: int) -> AuditProject:
        """创建项目（自动生成项目编号）"""
        # 生成项目编号: PRJ-YYYYMMDD-XXXX
        now = datetime.now()
        count_stmt = select(func.count()).select_from(AuditProject).where(
            AuditProject.firm_id == firm_id
        )
        count = (await db.execute(count_stmt)).scalar()
        project_code = f"PRJ-{now.strftime('%Y%m%d')}-{str(count + 1).zfill(4)}"

        project = AuditProject(
            firm_id=firm_id,
            project_code=project_code,
            project_status=1,  # 计划中
            created_by=created_by,
            **data.model_dump()
        )
        db.add(project)
        await db.flush()
        await db.refresh(project)
        return project

    async def update(self, db: AsyncSession, project_id: int, data: AuditProjectUpdate) -> Optional[AuditProject]:
        project = await self.get_by_id(db, project_id)
        if not project:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(project, field, value)
        await db.flush()
        await db.refresh(project)
        return project

    async def change_status(self, db: AsyncSession, project_id: int, new_status: int) -> Optional[AuditProject]:
        """变更项目状态"""
        project = await self.get_by_id(db, project_id)
        if not project:
            return None

        current = project.project_status
        if new_status not in self.STATUS_FLOW.get(current, []):
            raise ValueError(f"不允许从状态 {current} 变更为 {new_status}")

        project.project_status = new_status

        # 自动记录实际开始/结束日期
        if new_status == 2 and not project.actual_start_date:
            project.actual_start_date = datetime.now().strftime("%Y-%m-%d")
        elif new_status == 4:
            project.actual_end_date = datetime.now().strftime("%Y-%m-%d")

        await db.flush()
        await db.refresh(project)
        return project

    async def delete(self, db: AsyncSession, project_id: int) -> bool:
        project = await self.get_by_id(db, project_id)
        if not project:
            return False
        project.status = 0
        await db.flush()
        return True

    async def get_members(self, db: AsyncSession, project_id: int) -> List[ProjectMember]:
        """获取项目成员"""
        stmt = select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.status == 1
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def add_member(self, db: AsyncSession, project_id: int, staff_id: int, role_in_project: int) -> ProjectMember:
        """添加项目成员"""
        member = ProjectMember(
            project_id=project_id,
            staff_id=staff_id,
            role_in_project=role_in_project,
            join_date=datetime.now().strftime("%Y-%m-%d")
        )
        db.add(member)
        await db.flush()
        await db.refresh(member)
        return member

    async def remove_member(self, db: AsyncSession, member_id: int) -> bool:
        """移除项目成员"""
        stmt = select(ProjectMember).where(ProjectMember.id == member_id)
        result = await db.execute(stmt)
        member = result.scalar_one_or_none()
        if not member:
            return False
        member.leave_date = datetime.now().strftime("%Y-%m-%d")
        member.status = 0
        await db.flush()
        return True


class RiskAssessmentService:
    """风险评估服务"""

    async def get_list(
        self, db: AsyncSession,
        project_id: Optional[int] = None,
        page: int = 1, page_size: int = 20
    ) -> tuple[List[RiskAssessment], int]:
        """获取风险评估列表"""
        stmt = select(RiskAssessment).where(RiskAssessment.status == 1)
        if project_id:
            stmt = stmt.where(RiskAssessment.project_id == project_id)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(RiskAssessment.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, assessment_id: int) -> Optional[RiskAssessment]:
        stmt = select(RiskAssessment).where(RiskAssessment.id == assessment_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, data: RiskAssessmentCreate) -> RiskAssessment:
        assessment = RiskAssessment(**data.model_dump())
        db.add(assessment)
        await db.flush()
        await db.refresh(assessment)
        return assessment

    async def update(self, db: AsyncSession, assessment_id: int, data: RiskAssessmentUpdate) -> Optional[RiskAssessment]:
        assessment = await self.get_by_id(db, assessment_id)
        if not assessment:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(assessment, field, value)
        await db.flush()
        await db.refresh(assessment)
        return assessment

    async def delete(self, db: AsyncSession, assessment_id: int) -> bool:
        assessment = await self.get_by_id(db, assessment_id)
        if not assessment:
            return False
        assessment.status = 0
        await db.flush()
        return True


# 服务实例
client_service = ClientService()
audit_project_service = AuditProjectService()
risk_assessment_service = RiskAssessmentService()
