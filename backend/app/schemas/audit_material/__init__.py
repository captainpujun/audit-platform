"""
智审慧计 - 审计资料 Schema
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 账簿 ====================

class LedgerBase(BaseModel):
    """账簿基础模型"""
    ledger_name: str = Field(..., max_length=200, description="账簿名称")
    ledger_type: str = Field("general", description="账簿类型: general/subsidiary/auxiliary")
    company_name: Optional[str] = Field(None, max_length=200)
    fiscal_year: Optional[int] = None
    remarks: Optional[str] = None


class LedgerCreate(LedgerBase):
    """创建账簿"""
    project_id: int


class LedgerUpdate(BaseModel):
    """更新账簿"""
    ledger_name: Optional[str] = None
    ledger_type: Optional[str] = None
    company_name: Optional[str] = None
    fiscal_year: Optional[int] = None
    import_status: Optional[str] = None
    remarks: Optional[str] = None


class LedgerResponse(LedgerBase):
    """账簿响应"""
    id: int
    firm_id: int
    project_id: int
    voucher_count: int
    total_amount: float
    import_status: str
    file_path: Optional[str]
    imported_by: Optional[int]
    imported_at: Optional[str]
    status: int
    created_at: datetime
    updated_at: datetime
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


# ==================== 凭证 ====================

class VoucherBase(BaseModel):
    """凭证基础模型"""
    voucher_no: str = Field(..., max_length=50, description="凭证号")
    voucher_date: str = Field(..., description="凭证日期")
    voucher_type: str = Field("transfer", description="凭证类型: receipt/payment/transfer")
    summary: str = Field(..., max_length=500, description="摘要")
    debit_amount: float = Field(0.0, description="借方金额")
    credit_amount: float = Field(0.0, description="贷方金额")
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    counterparty: Optional[str] = None
    remarks: Optional[str] = None


class VoucherCreate(VoucherBase):
    """创建凭证"""
    ledger_id: int
    project_id: int


class VoucherUpdate(BaseModel):
    """更新凭证"""
    voucher_no: Optional[str] = None
    voucher_date: Optional[str] = None
    summary: Optional[str] = None
    debit_amount: Optional[float] = None
    credit_amount: Optional[float] = None
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    counterparty: Optional[str] = None
    remarks: Optional[str] = None


class VoucherResponse(VoucherBase):
    """凭证响应"""
    id: int
    firm_id: int
    ledger_id: int
    project_id: int
    is_sampled: int
    sampling_method: Optional[str]
    status: int
    created_at: datetime
    updated_at: datetime
    ai_result: Optional[str] = None
    ai_risk_level: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


# ==================== 附件 ====================

class AttachmentBase(BaseModel):
    """附件基础模型"""
    file_name: str = Field(..., max_length=300)
    file_type: str = Field(..., max_length=50)
    attachment_type: str = Field("other", description="附件类型")
    description: Optional[str] = None


class AttachmentCreate(AttachmentBase):
    """创建附件"""
    project_id: int
    voucher_id: Optional[int] = None
    file_path: str
    file_size: int = 0


class AttachmentResponse(AttachmentBase):
    """附件响应"""
    id: int
    firm_id: int
    project_id: int
    voucher_id: Optional[int]
    file_path: str
    file_size: int
    ocr_status: str
    ocr_result: Optional[str]
    uploaded_by: Optional[int]
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 智能抽样 ====================

class SamplingRequest(BaseModel):
    """智能抽样请求"""
    ledger_id: int
    project_id: int
    method: str = Field("random", description="抽样方法: random/systematic/risk_based")
    sample_size: int = Field(30, ge=1, le=1000, description="抽样数量")
    min_amount: Optional[float] = Field(None, description="最小金额筛选")
    max_amount: Optional[float] = Field(None, description="最大金额筛选")
    date_from: Optional[str] = None
    date_to: Optional[str] = None


class SamplingResponse(BaseModel):
    """智能抽样响应"""
    method: str
    total_vouchers: int
    sample_size: int
    sampled_vouchers: List[VoucherResponse]
    sampling_criteria: dict
