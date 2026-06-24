"""
智审慧计 - 异常告警 ORM模型
包含：告警规则、告警记录、站内通知
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class AlertRule(BaseModel):
    """告警规则表"""
    __tablename__ = "alert_rule"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    name: Mapped[str] = mapped_column(String(200), nullable=False, comment="规则名称")
    module: Mapped[str] = mapped_column(
        String(50), nullable=False,
        comment="关联模块: inventory/workpaper/voucher/rectification"
    )
    condition_field: Mapped[str] = mapped_column(String(100), nullable=False, comment="监控字段")
    condition_op: Mapped[str] = mapped_column(
        String(20), nullable=False,
        comment="运算符: gt/lt/gte/lte/eq/neq/contains"
    )
    condition_value: Mapped[str] = mapped_column(String(200), nullable=False, comment="阈值")
    severity: Mapped[int] = mapped_column(Integer, default=2, comment="严重程度: 1-低 2-中 3-高 4-紧急")
    enabled: Mapped[int] = mapped_column(Integer, default=1, comment="是否启用: 1-启用 0-禁用")
    notify_method: Mapped[str] = mapped_column(
        String(50), default="site", comment="通知方式: site/email/sms"
    )
    created_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="创建人ID")


class AlertRecord(BaseModel):
    """告警记录表"""
    __tablename__ = "alert_record"

    rule_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("alert_rule.id"), comment="触发规则ID")
    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="关联项目ID")
    severity: Mapped[int] = mapped_column(Integer, comment="严重程度")
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="告警标题")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="告警详情")
    source_module: Mapped[str] = mapped_column(String(50), nullable=True, comment="来源模块")
    source_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="来源数据ID")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-未处理 2-已确认 3-已忽略")
    acknowledged_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="确认人ID")
    acknowledged_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="确认时间")


class AlertNotification(BaseModel):
    """告警通知表（站内通知）"""
    __tablename__ = "alert_notification"

    alert_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("alert_record.id"), comment="告警ID")
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="接收用户ID")
    is_read: Mapped[int] = mapped_column(Integer, default=0, comment="是否已读: 0-未读 1-已读")
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="阅读时间")
