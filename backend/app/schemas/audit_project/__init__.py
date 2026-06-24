"""
智审慧计 - 审计项目 Schema
"""
from typing import Optional
from pydantic import BaseModel, Field
from datetime import date, datetime


# ==================== 被审计单位(客户) ====================

class ClientBase(BaseModel):
    """客户基础模型"""
    client_name: str = Field(..., max_length=200, description="客户名称")
    unified_credit_code: Optional[str] = Field(None, max_length=18, description="统一社会信用代码")
    industry: Optional[str] = Field(None, max_length=100, description="所属行业")
    enterprise_scale: Optional[int] = Field(None, description="企业规模: 1-大型 2-中型 3-小型 4-微型")
    legal_representative: Optional[str] = Field(None, max_length=50)
    contact_person: Optional[str] = Field(None, max_length=50)
    contact_phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None, max_length=500)
    risk_rating: Optional[int] = Field(None, description="风险评级: 1-低 2-中 3-高")


class ClientCreate(ClientBase):
    """创建客户请求"""
    pass


class ClientUpdate(BaseModel):
    """更新客户请求"""
    client_name: Optional[str] = None
    industry: Optional[str] = None
    enterprise_scale: Optional[int] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    risk_rating: Optional[int] = None
    status: Optional[int] = None


class ClientResponse(ClientBase):
    """客户响应模型"""
    id: int
    firm_id: int
    status: int
    created_at: datetime
    updated_at: datetime
    # AI扩展字段
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


# ==================== 审计项目 ====================

class AuditProjectBase(BaseModel):
    """审计项目基础模型"""
    project_name: str = Field(..., max_length=200, description="项目名称")
    project_type: int = Field(..., description="项目类型: 1-年度审计 2-专项审计 3-验资 4-清算审计 5-其他")
    client_id: int = Field(..., description="被审计单位ID")
    audit_period_start: Optional[date] = Field(None, description="审计期间开始")
    audit_period_end: Optional[date] = Field(None, description="审计期间结束")
    planned_start_date: Optional[date] = Field(None, description="计划开始日期")
    planned_end_date: Optional[date] = Field(None, description="计划结束日期")
    partner_id: Optional[int] = Field(None, description="项目合伙人ID")
    manager_id: Optional[int] = Field(None, description="项目经理ID")
    total_budget_hours: Optional[float] = Field(None, description="预算总工时")
    audit_fee: Optional[float] = Field(None, description="审计费用")
    remarks: Optional[str] = None


class AuditProjectCreate(AuditProjectBase):
    """创建审计项目请求"""
    pass


class AuditProjectUpdate(BaseModel):
    """更新审计项目请求"""
    project_name: Optional[str] = None
    project_type: Optional[int] = None
    audit_period_start: Optional[date] = None
    audit_period_end: Optional[date] = None
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    partner_id: Optional[int] = None
    manager_id: Optional[int] = None
    total_budget_hours: Optional[float] = None
    audit_fee: Optional[float] = None
    remarks: Optional[str] = None


class AuditProjectResponse(AuditProjectBase):
    """审计项目响应模型"""
    id: int
    firm_id: int
    project_code: str
    project_status: int
    actual_start_date: Optional[date]
    actual_end_date: Optional[date]
    engagement_letter_no: Optional[str]
    actual_hours: Optional[float]
    status: int
    created_by: Optional[int]
    created_at: datetime
    updated_at: datetime
    # AI扩展字段
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


# ==================== 风险评估 ====================

class RiskAssessmentBase(BaseModel):
    """风险评估基础模型"""
    assessment_type: int = Field(..., description="评估类型: 1-总体策略 2-具体计划")
    inherent_risk: Optional[int] = Field(None, description="固有风险: 1-低 2-中 3-高")
    control_risk: Optional[int] = Field(None, description="控制风险: 1-低 2-中 3-高")
    detection_risk: Optional[int] = Field(None, description="检查风险: 1-低 2-中 3-高")
    overall_risk: Optional[int] = Field(None, description="总体风险: 1-低 2-中 3-高")
    materiality_amount: Optional[float] = Field(None, description="重要性水平金额")
    assessment_content: Optional[str] = Field(None, description="评估内容")
    assessment_conclusion: Optional[str] = Field(None, description="评估结论")
    assessment_date: Optional[date] = None


class RiskAssessmentCreate(RiskAssessmentBase):
    """创建风险评估请求"""
    project_id: int
    assessor_id: Optional[int] = None


class RiskAssessmentUpdate(BaseModel):
    """更新风险评估请求"""
    inherent_risk: Optional[int] = None
    control_risk: Optional[int] = None
    detection_risk: Optional[int] = None
    overall_risk: Optional[int] = None
    materiality_amount: Optional[float] = None
    assessment_content: Optional[str] = None
    assessment_conclusion: Optional[str] = None
    reviewer_id: Optional[int] = None
    status: Optional[int] = None


class RiskAssessmentResponse(RiskAssessmentBase):
    """风险评估响应模型"""
    id: int
    project_id: int
    assessor_id: Optional[int]
    reviewer_id: Optional[int]
    status: int
    created_at: datetime
    updated_at: datetime
    # AI扩展字段
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True
