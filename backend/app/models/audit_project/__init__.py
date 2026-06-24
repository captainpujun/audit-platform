"""
智审慧计 - 审计项目 ORM模型
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, Float, Text, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import SoftDeleteModel


class Client(SoftDeleteModel):
    """被审计单位(客户)"""
    __tablename__ = "client"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    client_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="客户名称")
    unified_credit_code: Mapped[Optional[str]] = mapped_column(String(18), comment="统一社会信用代码")
    industry: Mapped[Optional[str]] = mapped_column(String(100), comment="所属行业")
    enterprise_scale: Mapped[Optional[int]] = mapped_column(Integer, comment="企业规模: 1-大型 2-中型 3-小型 4-微型")
    legal_representative: Mapped[Optional[str]] = mapped_column(String(50))
    contact_person: Mapped[Optional[str]] = mapped_column(String(50))
    contact_phone: Mapped[Optional[str]] = mapped_column(String(20))
    address: Mapped[Optional[str]] = mapped_column(String(500))
    risk_rating: Mapped[Optional[int]] = mapped_column(Integer, comment="风险评级: 1-低 2-中 3-高")

    # 关系
    projects: Mapped[List["AuditProject"]] = relationship(back_populates="client")


class AuditProject(SoftDeleteModel):
    """审计项目"""
    __tablename__ = "audit_project"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, comment="项目编号")
    project_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="项目名称")
    project_type: Mapped[int] = mapped_column(Integer, nullable=False, comment="项目类型: 1-年度审计 2-专项审计 3-验资 4-清算审计 5-其他")
    client_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("client.id"), nullable=False, comment="被审计单位ID")
    project_status: Mapped[int] = mapped_column(Integer, default=1, comment="项目状态: 1-计划中 2-进行中 3-复核中 4-已完成 5-已归档")
    audit_period_start: Mapped[Optional[str]] = mapped_column(String(20), comment="审计期间开始")
    audit_period_end: Mapped[Optional[str]] = mapped_column(String(20), comment="审计期间结束")
    planned_start_date: Mapped[Optional[str]] = mapped_column(String(20), comment="计划开始日期")
    planned_end_date: Mapped[Optional[str]] = mapped_column(String(20), comment="计划结束日期")
    actual_start_date: Mapped[Optional[str]] = mapped_column(String(20), comment="实际开始日期")
    actual_end_date: Mapped[Optional[str]] = mapped_column(String(20), comment="实际结束日期")
    partner_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="项目合伙人ID")
    manager_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="项目经理ID")
    engagement_letter_no: Mapped[Optional[str]] = mapped_column(String(50), comment="业务约定书编号")
    total_budget_hours: Mapped[Optional[float]] = mapped_column(Float, comment="预算总工时")
    actual_hours: Mapped[Optional[float]] = mapped_column(Float, comment="实际工时")
    audit_fee: Mapped[Optional[float]] = mapped_column(Float, comment="审计费用")
    created_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="创建人ID")
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    # 关系
    client: Mapped["Client"] = relationship(back_populates="projects")
    risk_assessments: Mapped[List["RiskAssessment"]] = relationship(back_populates="project")
    members: Mapped[List["ProjectMember"]] = relationship(back_populates="project")


class ProjectMember(SoftDeleteModel):
    """项目成员"""
    __tablename__ = "project_member"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    staff_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("staff.id"), nullable=False, comment="人员ID")
    role_in_project: Mapped[int] = mapped_column(Integer, nullable=False, comment="项目角色: 1-合伙人 2-项目经理 3-高级审计员 4-审计员 5-助理")
    join_date: Mapped[Optional[str]] = mapped_column(String(20), comment="加入日期")
    leave_date: Mapped[Optional[str]] = mapped_column(String(20), comment="离开日期")
    budget_hours: Mapped[Optional[float]] = mapped_column(Float, comment="分配预算工时")
    actual_hours: Mapped[Optional[float]] = mapped_column(Float, comment="实际工时")

    # 关系
    project: Mapped["AuditProject"] = relationship(back_populates="members")


class RiskAssessment(SoftDeleteModel):
    """风险评估"""
    __tablename__ = "risk_assessment"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    assessment_type: Mapped[int] = mapped_column(Integer, nullable=False, comment="评估类型: 1-总体策略 2-具体计划")
    inherent_risk: Mapped[Optional[int]] = mapped_column(Integer, comment="固有风险: 1-低 2-中 3-高")
    control_risk: Mapped[Optional[int]] = mapped_column(Integer, comment="控制风险: 1-低 2-中 3-高")
    detection_risk: Mapped[Optional[int]] = mapped_column(Integer, comment="检查风险: 1-低 2-中 3-高")
    overall_risk: Mapped[Optional[int]] = mapped_column(Integer, comment="总体风险: 1-低 2-中 3-高")
    materiality_amount: Mapped[Optional[float]] = mapped_column(Float, comment="重要性水平金额")
    assessment_content: Mapped[Optional[str]] = mapped_column(Text, comment="评估内容")
    assessment_conclusion: Mapped[Optional[str]] = mapped_column(Text, comment="评估结论")
    assessor_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="评估人ID")
    reviewer_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="复核人ID")
    assessment_date: Mapped[Optional[str]] = mapped_column(String(20), comment="评估日期")

    # 关系
    project: Mapped["AuditProject"] = relationship(back_populates="risk_assessments")
