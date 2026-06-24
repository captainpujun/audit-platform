"""
智审慧计 - 报告生成 Schema
"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 报告模板 ====================

class ReportTemplateBase(BaseModel):
    name: str = Field(..., max_length=200, description="模板名称")
    type: str = Field(..., max_length=50, description="模板类型: inventory_monthly/audit_finding/risk_assessment/custom")
    content_template: str = Field(..., description="HTML模板内容(含{{变量}}占位符)")
    description: Optional[str] = Field(None, max_length=500, description="模板描述")
    is_builtin: int = Field(0, description="是否内置模板: 0-自定义 1-内置")
    status: int = Field(1, description="状态: 1-启用 0-禁用")


class ReportTemplateCreate(ReportTemplateBase):
    firm_id: int = Field(..., description="事务所ID")


class ReportTemplateUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200, description="模板名称")
    type: Optional[str] = Field(None, max_length=50, description="模板类型")
    content_template: Optional[str] = Field(None, description="HTML模板内容")
    description: Optional[str] = Field(None, max_length=500, description="模板描述")
    is_builtin: Optional[int] = Field(None, description="是否内置模板")
    status: Optional[int] = Field(None, description="状态")


class ReportTemplateResponse(ReportTemplateBase):
    id: int
    firm_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 生成的报告 ====================

class GeneratedReportCreate(BaseModel):
    template_id: int = Field(..., description="模板ID")
    project_id: Optional[int] = Field(None, description="关联项目ID")
    title: str = Field(..., max_length=200, description="报告标题")
    data_context: Dict[str, Any] = Field(default_factory=dict, description="报告数据上下文")
    ai_model: Optional[str] = Field(None, max_length=50, description="AI模型: gpt-4o/claude-3 等")
    format: str = Field("html", description="输出格式: html/pdf")


class GeneratedReportResponse(BaseModel):
    id: int
    firm_id: int
    template_id: Optional[int] = None
    project_id: Optional[int] = None
    title: str
    content_html: Optional[str] = None
    content_json: Optional[str] = None
    format: str = "html"
    status: int = 1
    generated_by: Optional[int] = None
    ai_model: Optional[str] = None
    ai_summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
