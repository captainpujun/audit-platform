"""
智审慧计 - 错报整改 Schema
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 错报 ====================

class MisstatementBase(BaseModel):
    """错报基础模型"""
    misstatement_type: str = Field(..., description="错报类型: material/significant/immaterial")
    category: Optional[str] = Field(None, description="错报分类: accounting/disclosure/other")
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    debit_amount: float = Field(0.0)
    credit_amount: float = Field(0.0)
    net_effect: float = Field(0.0)
    description: str = Field(..., description="错报描述")
    cause_analysis: Optional[str] = None
    suggestion: Optional[str] = None
    client_response: Optional[str] = None
    rectification_deadline: Optional[str] = None


class MisstatementCreate(MisstatementBase):
    """创建错报"""
    project_id: int
    workpaper_id: Optional[int] = None


class MisstatementUpdate(BaseModel):
    """更新错报"""
    misstatement_type: Optional[str] = None
    category: Optional[str] = None
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    debit_amount: Optional[float] = None
    credit_amount: Optional[float] = None
    net_effect: Optional[float] = None
    description: Optional[str] = None
    cause_analysis: Optional[str] = None
    suggestion: Optional[str] = None
    client_response: Optional[str] = None
    rectification_status: Optional[str] = None
    rectification_deadline: Optional[str] = None
    rectification_result: Optional[str] = None


class MisstatementResponse(MisstatementBase):
    """错报响应"""
    id: int
    firm_id: int
    project_id: int
    misstatement_code: str
    rectification_status: str
    rectification_result: Optional[str]
    verified_by: Optional[int]
    verified_at: Optional[str]
    discovered_by: Optional[int]
    workpaper_id: Optional[int]
    status: int
    created_at: datetime
    updated_at: datetime
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


# ==================== 整改跟踪 ====================

class TrackingCreate(BaseModel):
    """创建跟踪记录"""
    misstatement_id: int
    action: str = Field(..., description="操作类型: create/assign/progress/verify/close")
    content: str
    progress: Optional[int] = Field(None, ge=0, le=100)
    attachments: Optional[str] = None


class TrackingResponse(BaseModel):
    """跟踪记录响应"""
    id: int
    misstatement_id: int
    action: str
    action_by: int
    content: str
    progress: Optional[int]
    attachments: Optional[str]
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 整改统计 ====================

class RectificationStats(BaseModel):
    """整改统计数据"""
    total: int = 0
    open_count: int = 0
    in_progress_count: int = 0
    resolved_count: int = 0
    closed_count: int = 0
    resolution_rate: float = 0.0
    overdue_count: int = 0
