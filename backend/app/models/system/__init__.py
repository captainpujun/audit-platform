"""
智审慧计 - 系统设置 ORM模型
包含：字典类型、字典数据、操作日志
"""
from typing import Optional
from sqlalchemy import BigInteger, String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class SysDictType(BaseModel):
    """字典类型表"""

    __tablename__ = "sys_dict_type"

    dict_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="字典名称")
    dict_code: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, comment="字典编码")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-启用 0-禁用")
    remark: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="备注")


class SysDictData(BaseModel):
    """字典数据表"""

    __tablename__ = "sys_dict_data"

    dict_code: Mapped[str] = mapped_column(String(100), nullable=False, index=True, comment="字典编码")
    dict_label: Mapped[str] = mapped_column(String(200), nullable=False, comment="字典标签")
    dict_value: Mapped[str] = mapped_column(String(200), nullable=False, comment="字典值")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-启用 0-禁用")
    remark: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="备注")


class SysOperationLog(BaseModel):
    """操作日志表"""

    __tablename__ = "sys_operation_log"

    operator: Mapped[str] = mapped_column(String(100), nullable=False, comment="操作人")
    operator_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="操作人ID")
    op_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="操作类型: login/create/update/delete/export")
    module: Mapped[str] = mapped_column(String(100), nullable=False, comment="所属模块")
    description: Mapped[str] = mapped_column(String(500), nullable=False, comment="操作描述")
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="IP地址")
    request_method: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, comment="请求方法")
    request_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="请求URL")
    request_body: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="请求体(敏感操作记录)")
    response_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="响应状态码")
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="浏览器UA")
