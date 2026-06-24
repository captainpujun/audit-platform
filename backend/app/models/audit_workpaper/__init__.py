"""
智审慧计 - 审计底稿 ORM模型
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, Float, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import SoftDeleteModel


class WorkpaperTemplate(SoftDeleteModel):
    """底稿模板"""
    __tablename__ = "workpaper_template"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    template_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="模板名称")
    template_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="模板编码")
    category: Mapped[str] = mapped_column(String(50), nullable=False, comment="模板分类")
    content_template: Mapped[Optional[str]] = mapped_column(Text, comment="内容模板")
    procedure_template: Mapped[Optional[str]] = mapped_column(Text, comment="审计程序模板JSON")
    conclusion_template: Mapped[Optional[str]] = mapped_column(Text, comment="结论模板")
    is_system: Mapped[int] = mapped_column(Integer, default=0, comment="是否系统模板: 0-否 1-是")
    created_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class Workpaper(SoftDeleteModel):
    """审计底稿"""
    __tablename__ = "workpaper"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    template_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("workpaper_template.id"), comment="模板ID")
    workpaper_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="底稿编号")
    workpaper_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="底稿名称")
    workpaper_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="底稿类型")
    content: Mapped[Optional[str]] = mapped_column(Text, comment="底稿内容")
    audit_procedures: Mapped[Optional[str]] = mapped_column(Text, comment="审计程序JSON")
    conclusion: Mapped[Optional[str]] = mapped_column(Text, comment="审计结论")
    wp_status: Mapped[str] = mapped_column(String(20), default="draft", comment="状态: draft/pending/approved/rejected/archived")
    version: Mapped[int] = mapped_column(Integer, default=1, comment="版本号")
    author_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="编制人ID")
    reviewer_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="复核人ID")
    review_comment: Mapped[Optional[str]] = mapped_column(Text, comment="复核意见")
    reviewed_at: Mapped[Optional[str]] = mapped_column(String(20), comment="复核时间")
    submitted_at: Mapped[Optional[str]] = mapped_column(String(20), comment="提交时间")
    approved_at: Mapped[Optional[str]] = mapped_column(String(20), comment="通过时间")
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    # 关系
    versions: Mapped[List["WorkpaperVersion"]] = relationship(back_populates="workpaper")
    review_logs: Mapped[List["WorkpaperReviewLog"]] = relationship(back_populates="workpaper")


class WorkpaperVersion(SoftDeleteModel):
    """底稿版本记录"""
    __tablename__ = "workpaper_version"

    workpaper_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("workpaper.id"), nullable=False, comment="底稿ID")
    version_no: Mapped[int] = mapped_column(Integer, nullable=False, comment="版本号")
    content: Mapped[Optional[str]] = mapped_column(Text, comment="内容快照")
    audit_procedures: Mapped[Optional[str]] = mapped_column(Text, comment="审计程序快照")
    conclusion: Mapped[Optional[str]] = mapped_column(Text, comment="结论快照")
    change_summary: Mapped[Optional[str]] = mapped_column(String(500), comment="变更说明")
    created_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"))

    # 关系
    workpaper: Mapped["Workpaper"] = relationship(back_populates="versions")


class WorkpaperReviewLog(SoftDeleteModel):
    """底稿复核日志"""
    __tablename__ = "workpaper_review_log"

    workpaper_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("workpaper.id"), nullable=False, comment="底稿ID")
    action: Mapped[str] = mapped_column(String(20), nullable=False, comment="操作: submit/approve/reject/return")
    reviewer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("staff.id"), nullable=False, comment="操作人ID")
    comment: Mapped[Optional[str]] = mapped_column(Text, comment="复核意见")

    # 关系
    workpaper: Mapped["Workpaper"] = relationship(back_populates="review_logs")
