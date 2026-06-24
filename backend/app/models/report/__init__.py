"""
智审慧计 - 报告生成 ORM模型
report_template 存 audit_core 库
generated_report 存 audit_ai 库 (因为包含AI生成内容)
"""
from typing import Optional
from datetime import datetime
from sqlalchemy import BigInteger, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel
from app.db.session import BaseAI


class ReportTemplate(BaseModel):
    """报告模板表 (audit_core库)"""
    __tablename__ = "report_template"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    name: Mapped[str] = mapped_column(String(200), nullable=False, comment="模板名称")
    type: Mapped[str] = mapped_column(
        String(50), nullable=False,
        comment="模板类型: inventory_monthly/audit_finding/risk_assessment/custom"
    )
    content_template: Mapped[str] = mapped_column(Text, nullable=False, comment="HTML模板内容(含{{变量}}占位符)")
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="模板描述")
    is_builtin: Mapped[int] = mapped_column(Integer, default=0, comment="是否内置模板: 0-自定义 1-内置")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-启用 0-禁用")


class GeneratedReport(BaseAI):
    """生成的报告表 (audit_ai库)"""
    __tablename__ = "generated_report"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    template_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="使用的模板ID")
    project_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="关联项目ID")
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="报告标题")
    content_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="渲染后的HTML内容")
    content_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="结构化数据JSON")
    format: Mapped[str] = mapped_column(String(20), default="html", comment="输出格式: html/pdf")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-草稿 2-已发布 3-已归档")
    generated_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="生成人ID")
    ai_model: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="使用的AI模型")
    ai_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="AI生成的摘要")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    def to_dict(self):
        """将ORM对象转换为字典"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result
