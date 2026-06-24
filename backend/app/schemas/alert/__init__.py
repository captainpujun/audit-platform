"""
智审慧计 - 异常告警 Schema
"""
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 告警规则 ====================

class AlertRuleBase(BaseModel):
    name: str = Field(..., max_length=200, description="规则名称")
    module: str = Field(..., max_length=50, description="关联模块: inventory/workpaper/voucher/rectification")
    condition_field: str = Field(..., max_length=100, description="监控字段")
    condition_op: str = Field(..., max_length=20, description="运算符: gt/lt/gte/lte/eq/neq/contains")
    condition_value: str = Field(..., max_length=200, description="阈值")
    severity: int = Field(2, description="严重程度: 1-低 2-中 3-高 4-紧急")
    enabled: int = Field(1, description="是否启用: 1-启用 0-禁用")
    notify_method: str = Field("site", max_length=50, description="通知方式: site/email/sms")


class AlertRuleCreate(AlertRuleBase):
    firm_id: int = Field(..., description="事务所ID")


class AlertRuleUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200, description="规则名称")
    module: Optional[str] = Field(None, max_length=50, description="关联模块")
    condition_field: Optional[str] = Field(None, max_length=100, description="监控字段")
    condition_op: Optional[str] = Field(None, max_length=20, description="运算符")
    condition_value: Optional[str] = Field(None, max_length=200, description="阈值")
    severity: Optional[int] = Field(None, description="严重程度")
    enabled: Optional[int] = Field(None, description="是否启用")
    notify_method: Optional[str] = Field(None, max_length=50, description="通知方式")


class AlertRuleResponse(AlertRuleBase):
    id: int
    firm_id: int
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 告警记录 ====================

class AlertRecordResponse(BaseModel):
    id: int
    rule_id: int
    firm_id: int
    project_id: Optional[int] = None
    severity: int
    title: str
    content: str
    source_module: Optional[str] = None
    source_id: Optional[int] = None
    status: int
    acknowledged_by: Optional[int] = None
    acknowledged_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 告警通知 ====================

class AlertNotificationResponse(BaseModel):
    id: int
    alert_id: int
    user_id: int
    is_read: int
    read_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
