"""
智审慧计 - 系统设置 Schema
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 字典类型 ====================

class DictTypeBase(BaseModel):
    dict_name: str = Field(..., max_length=100, description="字典名称")
    dict_code: str = Field(..., max_length=100, description="字典编码")
    status: int = Field(1, description="状态: 1-启用 0-禁用")
    remark: Optional[str] = Field(None, max_length=500, description="备注")


class DictTypeCreate(DictTypeBase):
    pass


class DictTypeUpdate(BaseModel):
    dict_name: Optional[str] = Field(None, max_length=100, description="字典名称")
    status: Optional[int] = Field(None, description="状态: 1-启用 0-禁用")
    remark: Optional[str] = Field(None, max_length=500, description="备注")


class DictTypeResponse(DictTypeBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 字典数据 ====================

class DictDataBase(BaseModel):
    dict_code: str = Field(..., max_length=100, description="字典编码")
    dict_label: str = Field(..., max_length=200, description="字典标签")
    dict_value: str = Field(..., max_length=200, description="字典值")
    sort_order: int = Field(0, description="排序")
    status: int = Field(1, description="状态: 1-启用 0-禁用")
    remark: Optional[str] = Field(None, max_length=500, description="备注")


class DictDataCreate(DictDataBase):
    pass


class DictDataUpdate(BaseModel):
    dict_label: Optional[str] = Field(None, max_length=200, description="字典标签")
    dict_value: Optional[str] = Field(None, max_length=200, description="字典值")
    sort_order: Optional[int] = Field(None, description="排序")
    status: Optional[int] = Field(None, description="状态: 1-启用 0-禁用")
    remark: Optional[str] = Field(None, max_length=500, description="备注")


class DictDataResponse(DictDataBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 操作日志 ====================

class OperationLogResponse(BaseModel):
    id: int
    operator: str
    operator_id: Optional[int] = None
    op_type: str
    module: str
    description: str
    ip_address: Optional[str] = None
    request_method: Optional[str] = None
    request_url: Optional[str] = None
    request_body: Optional[str] = None
    response_code: Optional[int] = None
    user_agent: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
