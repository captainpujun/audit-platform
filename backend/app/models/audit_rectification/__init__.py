"""
智审慧计 - 审计错报整改 ORM模型
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, Float, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import SoftDeleteModel


class Misstatement(SoftDeleteModel):
    """审计错报"""
    __tablename__ = "misstatement"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    misstatement_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="错报编号")
    misstatement_type: Mapped[str] = mapped_column(String(20), nullable=False, comment="错报类型: material/significant/immaterial")
    category: Mapped[Optional[str]] = mapped_column(String(50), comment="错报分类: accounting/disclosure/other")
    account_code: Mapped[Optional[str]] = mapped_column(String(50), comment="涉及科目编码")
    account_name: Mapped[Optional[str]] = mapped_column(String(200), comment="涉及科目名称")
    debit_amount: Mapped[float] = mapped_column(Float, default=0.0, comment="借方调整金额")
    credit_amount: Mapped[float] = mapped_column(Float, default=0.0, comment="贷方调整金额")
    net_effect: Mapped[float] = mapped_column(Float, default=0.0, comment="净影响金额")
    description: Mapped[str] = mapped_column(Text, nullable=False, comment="错报描述")
    cause_analysis: Mapped[Optional[str]] = mapped_column(Text, comment="原因分析")
    suggestion: Mapped[Optional[str]] = mapped_column(Text, comment="审计建议")
    client_response: Mapped[Optional[str]] = mapped_column(Text, comment="客户回应")
    rectification_status: Mapped[str] = mapped_column(String(20), default="open", comment="整改状态: open/in_progress/resolved/closed")
    rectification_deadline: Mapped[Optional[str]] = mapped_column(String(20), comment="整改截止日期")
    rectification_result: Mapped[Optional[str]] = mapped_column(Text, comment="整改结果")
    verified_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="验证人ID")
    verified_at: Mapped[Optional[str]] = mapped_column(String(20), comment="验证时间")
    discovered_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="发现人ID")
    workpaper_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("workpaper.id"), comment="关联底稿ID")

    # 关系
    tracking_records: Mapped[List["RectificationTracking"]] = relationship(back_populates="misstatement")


class RectificationTracking(SoftDeleteModel):
    """整改跟踪记录"""
    __tablename__ = "rectification_tracking"

    misstatement_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("misstatement.id"), nullable=False, comment="错报ID")
    action: Mapped[str] = mapped_column(String(50), nullable=False, comment="操作类型: create/assign/progress/verify/close")
    action_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("staff.id"), nullable=False, comment="操作人ID")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="跟踪内容")
    progress: Mapped[Optional[int]] = mapped_column(Integer, comment="整改进度: 0-100")
    attachments: Mapped[Optional[str]] = mapped_column(Text, comment="附件JSON")

    # 关系
    misstatement: Mapped["Misstatement"] = relationship(back_populates="tracking_records")
