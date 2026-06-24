"""
智审慧计 - 审计底稿 Schema
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 底稿模板 ====================

class WorkpaperTemplateBase(BaseModel):
    """底稿模板基础模型"""
    template_name: str = Field(..., max_length=200)
    template_code: str = Field(..., max_length=50)
    category: str = Field(..., max_length=50)
    content_template: Optional[str] = None
    procedure_template: Optional[str] = None
    conclusion_template: Optional[str] = None
    is_system: int = Field(0)
    sort_order: int = Field(0)


class WorkpaperTemplateCreate(WorkpaperTemplateBase):
    """创建底稿模板"""
    pass


class WorkpaperTemplateUpdate(BaseModel):
    """更新底稿模板"""
    template_name: Optional[str] = None
    category: Optional[str] = None
    content_template: Optional[str] = None
    procedure_template: Optional[str] = None
    conclusion_template: Optional[str] = None
    sort_order: Optional[int] = None
    status: Optional[int] = None


class WorkpaperTemplateResponse(WorkpaperTemplateBase):
    """底稿模板响应"""
    id: int
    firm_id: int
    created_by: Optional[int]
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 底稿 ====================

class WorkpaperBase(BaseModel):
    """底稿基础模型"""
    workpaper_name: str = Field(..., max_length=200)
    workpaper_type: str = Field(..., max_length=50)
    content: Optional[str] = None
    audit_procedures: Optional[str] = None
    conclusion: Optional[str] = None
    remarks: Optional[str] = None


class WorkpaperCreate(WorkpaperBase):
    """创建底稿"""
    project_id: int
    template_id: Optional[int] = None
    workpaper_code: Optional[str] = None


class WorkpaperUpdate(BaseModel):
    """更新底稿"""
    workpaper_name: Optional[str] = None
    workpaper_type: Optional[str] = None
    content: Optional[str] = None
    audit_procedures: Optional[str] = None
    conclusion: Optional[str] = None
    remarks: Optional[str] = None


class WorkpaperResponse(WorkpaperBase):
    """底稿响应"""
    id: int
    firm_id: int
    project_id: int
    template_id: Optional[int]
    workpaper_code: str
    wp_status: str
    version: int
    author_id: Optional[int]
    reviewer_id: Optional[int]
    review_comment: Optional[str]
    reviewed_at: Optional[str]
    submitted_at: Optional[str]
    approved_at: Optional[str]
    status: int
    created_at: datetime
    updated_at: datetime
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


class WorkpaperReviewAction(BaseModel):
    """底稿复核操作"""
    action: str = Field(..., description="操作: submit/approve/reject/return")
    comment: Optional[str] = None


# ==================== 底稿版本 ====================

class WorkpaperVersionResponse(BaseModel):
    """底稿版本响应"""
    id: int
    workpaper_id: int
    version_no: int
    content: Optional[str]
    change_summary: Optional[str]
    created_by: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 复核日志 ====================

class WorkpaperReviewLogResponse(BaseModel):
    """复核日志响应"""
    id: int
    workpaper_id: int
    action: str
    reviewer_id: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
