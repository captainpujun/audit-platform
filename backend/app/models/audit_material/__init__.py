"""
智审慧计 - 审计资料 ORM模型
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, Float, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import SoftDeleteModel


class Ledger(SoftDeleteModel):
    """账簿/台账"""
    __tablename__ = "ledger"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    ledger_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="账簿名称")
    ledger_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="账簿类型: general/subsidiary/auxiliary")
    company_name: Mapped[Optional[str]] = mapped_column(String(200), comment="公司名称")
    fiscal_year: Mapped[Optional[int]] = mapped_column(Integer, comment="会计年度")
    voucher_count: Mapped[int] = mapped_column(Integer, default=0, comment="凭证数量")
    total_amount: Mapped[float] = mapped_column(Float, default=0.0, comment="总金额")
    import_status: Mapped[str] = mapped_column(String(20), default="pending", comment="导入状态: pending/importing/completed/failed")
    file_path: Mapped[Optional[str]] = mapped_column(String(500), comment="源文件路径")
    imported_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="导入人ID")
    imported_at: Mapped[Optional[str]] = mapped_column(String(20), comment="导入时间")
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    # 关系
    vouchers: Mapped[List["Voucher"]] = relationship(back_populates="ledger")


class Voucher(SoftDeleteModel):
    """凭证"""
    __tablename__ = "voucher"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    ledger_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("ledger.id"), nullable=False, comment="账簿ID")
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    voucher_no: Mapped[str] = mapped_column(String(50), nullable=False, comment="凭证号")
    voucher_date: Mapped[str] = mapped_column(String(20), nullable=False, comment="凭证日期")
    voucher_type: Mapped[str] = mapped_column(String(20), default="transfer", comment="凭证类型: receipt/payment/transfer")
    summary: Mapped[str] = mapped_column(String(500), nullable=False, comment="摘要")
    debit_amount: Mapped[float] = mapped_column(Float, default=0.0, comment="借方金额")
    credit_amount: Mapped[float] = mapped_column(Float, default=0.0, comment="贷方金额")
    account_code: Mapped[Optional[str]] = mapped_column(String(50), comment="科目编码")
    account_name: Mapped[Optional[str]] = mapped_column(String(200), comment="科目名称")
    counterparty: Mapped[Optional[str]] = mapped_column(String(200), comment="对方单位")
    is_sampled: Mapped[int] = mapped_column(Integer, default=0, comment="是否被抽中: 0-否 1-是")
    sampling_method: Mapped[Optional[str]] = mapped_column(String(50), comment="抽样方法")
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    # 关系
    ledger: Mapped["Ledger"] = relationship(back_populates="vouchers")
    attachments: Mapped[List["Attachment"]] = relationship(back_populates="voucher")


class Attachment(SoftDeleteModel):
    """附件"""
    __tablename__ = "attachment"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="项目ID")
    voucher_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("voucher.id"), comment="关联凭证ID")
    file_name: Mapped[str] = mapped_column(String(300), nullable=False, comment="文件名")
    file_path: Mapped[str] = mapped_column(String(500), nullable=False, comment="文件路径")
    file_size: Mapped[int] = mapped_column(BigInteger, default=0, comment="文件大小(字节)")
    file_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="文件类型")
    attachment_type: Mapped[str] = mapped_column(String(50), default="other", comment="附件类型: bank_statement/invoice/contract/confirmation/minutes/other")
    ocr_status: Mapped[str] = mapped_column(String(20), default="pending", comment="OCR状态: pending/processing/completed/failed")
    ocr_result: Mapped[Optional[str]] = mapped_column(Text, comment="OCR识别结果")
    uploaded_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="上传人ID")
    description: Mapped[Optional[str]] = mapped_column(String(500), comment="描述")

    # 关系
    voucher: Mapped[Optional["Voucher"]] = relationship(back_populates="attachments")
