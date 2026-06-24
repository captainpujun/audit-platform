"""
智审慧计 - 库存分析 ORM模型
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, Float, Boolean, Text, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import SoftDeleteModel


class InventoryProduct(SoftDeleteModel):
    """商品基础信息"""
    __tablename__ = "inventory_product"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    product_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="商品编码")
    product_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="商品名称")
    category: Mapped[Optional[str]] = mapped_column(String(100), comment="品类")
    brand: Mapped[Optional[str]] = mapped_column(String(100), comment="品牌")
    specification: Mapped[Optional[str]] = mapped_column(String(200), comment="规格型号")
    unit: Mapped[Optional[str]] = mapped_column(String(20), comment="单位")

    # 关系
    ledger_records: Mapped[List["InventoryLedger"]] = relationship(back_populates="product")
    expiry_records: Mapped[List["InventoryExpiry"]] = relationship(back_populates="product")
    analysis_results: Mapped[List["InventoryAnalysisResult"]] = relationship(back_populates="product")


class InventoryLedger(SoftDeleteModel):
    """进销存台账数据"""
    __tablename__ = "inventory_ledger"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inventory_product.id"), nullable=False, comment="商品ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")

    opening_stock_financial: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期初库存_财务口径")
    opening_stock_business: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期初库存_业务口径")
    purchases_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="采购额_分析月")
    purchases_prev1: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="采购额_前1月")
    purchases_prev2: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="采购额_前2月")
    sales_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_分析月")
    sales_prev1: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_前1月")
    sales_prev2: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_前2月")
    sales_cost_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售成本_分析月")
    sales_cost_prev1: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售成本_前1月")
    sales_cost_prev2: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售成本_前2月")
    closing_stock_financial: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存_财务口径")
    closing_stock_business: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存_业务口径")

    # V2新增字段
    supplier_name: Mapped[Optional[str]] = mapped_column(String(200), comment="供应商名称")
    buyer_name: Mapped[Optional[str]] = mapped_column(String(100), comment="采购员名称")

    # 关系
    product: Mapped["InventoryProduct"] = relationship(back_populates="ledger_records")


class InventoryExpiry(SoftDeleteModel):
    """效期明细数据"""
    __tablename__ = "inventory_expiry"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inventory_product.id"), nullable=False, comment="商品ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")

    batch_no: Mapped[Optional[str]] = mapped_column(String(50), comment="批次号")
    expiry_date: Mapped[Optional[str]] = mapped_column(String(20), comment="失效日期")
    quantity: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="数量")
    amount: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="金额")
    supplier_name: Mapped[Optional[str]] = mapped_column(String(200), comment="供应商名称")
    supplier_returnable: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, comment="供应商可退换货")

    # 关系
    product: Mapped["InventoryProduct"] = relationship(back_populates="expiry_records")


class InventoryAnalysisResult(SoftDeleteModel):
    """库存分析计算结果"""
    __tablename__ = "inventory_analysis_result"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inventory_product.id"), nullable=False, comment="商品ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")

    # 商品信息冗余
    product_code: Mapped[Optional[str]] = mapped_column(String(50), comment="商品编码")
    product_name: Mapped[Optional[str]] = mapped_column(String(200), comment="商品名称")
    category: Mapped[Optional[str]] = mapped_column(String(100), comment="品类")

    # 排名
    stock_rank: Mapped[Optional[int]] = mapped_column(Integer, comment="库存金额排名")

    # 库存余额
    opening_stock: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期初库存")
    closing_stock_financial: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存_财务口径")
    closing_stock_business: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存_业务口径")
    stock_diff: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="库存余额差异")
    stock_diff_flag: Mapped[Optional[str]] = mapped_column(String(20), comment="差异标记")

    # 效期分析
    expiry_segment: Mapped[Optional[str]] = mapped_column(String(20), comment="效期分段")
    months_to_expiry: Mapped[Optional[float]] = mapped_column(Float, comment="距过期月数")
    depreciation_amount: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="跌价计提金额")
    depreciation_rate: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="跌价计提比例")
    supplier_deductible: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="供应商可扣金额")
    net_depreciation: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="净跌价")

    # 周转分析
    turnover_type: Mapped[Optional[str]] = mapped_column(String(20), comment="周转类型")
    turnover_days: Mapped[Optional[float]] = mapped_column(Float, comment="库存周转天数")
    stock_share: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="库存占比(%)")

    # 采购额
    purchases_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="采购额_分析月")
    purchases_prev1: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="采购额_前1月")
    purchases_prev2: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="采购额_前2月")

    # 销售成本
    sales_cost_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售成本_分析月")
    sales_cost_prev1: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售成本_前1月")
    sales_cost_prev2: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售成本_前2月")

    # TOP标记
    is_near_expiry_top: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, comment="是否近效期TOP")
    is_slow_moving_top: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, comment="是否慢周转TOP")

    # V2新增：销售额（用于库销比计算）
    sales_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_分析月")
    sales_prev1: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_前1月")
    sales_prev2: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_前2月")
    sales_prev3: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="销售额_前3月")

    # V2新增：核心指标
    inventory_sales_ratio: Mapped[Optional[float]] = mapped_column(Float, comment="库销比=期末库存/月销售额")
    yoy_change: Mapped[Optional[float]] = mapped_column(Float, comment="同比变化率(%)")
    mom_change: Mapped[Optional[float]] = mapped_column(Float, comment="环比变化率(%)")

    # V2新增：维度冗余
    supplier_name: Mapped[Optional[str]] = mapped_column(String(200), comment="供应商名称")
    buyer_name: Mapped[Optional[str]] = mapped_column(String(100), comment="采购员名称")

    # 关系
    product: Mapped["InventoryProduct"] = relationship(back_populates="analysis_results")


class InventorySummary(SoftDeleteModel):
    """库存分析汇总统计"""
    __tablename__ = "inventory_summary"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")

    total_products: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="商品总数")
    total_closing_stock_financial: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存总额_财务")
    total_closing_stock_business: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存总额_业务")
    total_stock_diff: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="差异合计")
    total_net_depreciation: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="净跌价合计")
    avg_turnover_days: Mapped[Optional[float]] = mapped_column(Float, comment="平均周转天数")
    no_sales_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="不动销品数")
    near_expiry_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="近效期品数")

    # 分布JSON
    category_distribution: Mapped[Optional[str]] = mapped_column(Text, comment="品类分布JSON")
    turnover_distribution: Mapped[Optional[str]] = mapped_column(Text, comment="周转类型分布JSON")
    expiry_distribution: Mapped[Optional[str]] = mapped_column(Text, comment="效期分布JSON")


# ==================== V2新增模型 ====================

class InventorySupplierSummary(SoftDeleteModel):
    """供应商维度汇总"""
    __tablename__ = "inventory_supplier_summary"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")
    supplier_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="供应商名称")

    total_stock_balance: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="库存余额")
    total_stock_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="SKU数量")
    avg_turnover_days: Mapped[Optional[float]] = mapped_column(Float, comment="平均周转天数")
    inventory_sales_ratio: Mapped[Optional[float]] = mapped_column(Float, comment="库销比")
    total_expired_amount: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="过期金额")
    total_near_expiry_amount: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="近效期金额")
    avg_sales_3m: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="近3月平均销售")


class InventoryBuyerSummary(SoftDeleteModel):
    """采购员维度汇总"""
    __tablename__ = "inventory_buyer_summary"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")
    buyer_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="采购员名称")

    total_stock_balance: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="库存余额")
    total_sku_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="SKU数量")
    avg_turnover_days: Mapped[Optional[float]] = mapped_column(Float, comment="平均周转天数")
    no_sales_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="不动销品数")
    expired_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="过期品数")
    near_expiry_count: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="近效期品数")
    turnover_score: Mapped[Optional[float]] = mapped_column(Float, comment="周转评分(0-100)")
    expiry_score: Mapped[Optional[float]] = mapped_column(Float, comment="效期评分(0-100)")
    stocking_score: Mapped[Optional[float]] = mapped_column(Float, comment="备货评分(0-100)")


class InventoryPeriodComparison(SoftDeleteModel):
    """多期对比结果"""
    __tablename__ = "inventory_period_comparison"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("audit_project.id"), nullable=False, comment="审计项目ID")
    period: Mapped[str] = mapped_column(String(7), nullable=False, comment="期间(YYYY-MM)")
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inventory_product.id"), nullable=False, comment="商品ID")

    product_code: Mapped[Optional[str]] = mapped_column(String(50), comment="商品编码")
    product_name: Mapped[Optional[str]] = mapped_column(String(200), comment="商品名称")
    category: Mapped[Optional[str]] = mapped_column(String(100), comment="品类")
    supplier_name: Mapped[Optional[str]] = mapped_column(String(200), comment="供应商名称")
    buyer_name: Mapped[Optional[str]] = mapped_column(String(100), comment="采购员名称")

    closing_stock_financial: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="期末库存")
    sales_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="当月销售额")
    sales_cost_current: Mapped[Optional[float]] = mapped_column(Float, default=0, comment="当月销售成本")
    turnover_days: Mapped[Optional[float]] = mapped_column(Float, comment="周转天数")
    inventory_sales_ratio: Mapped[Optional[float]] = mapped_column(Float, comment="库销比")

    yoy_stock_change: Mapped[Optional[float]] = mapped_column(Float, comment="库存同比变化率(%)")
    mom_stock_change: Mapped[Optional[float]] = mapped_column(Float, comment="库存环比变化率(%)")
    yoy_sales_change: Mapped[Optional[float]] = mapped_column(Float, comment="销售同比变化率(%)")
    mom_sales_change: Mapped[Optional[float]] = mapped_column(Float, comment="销售环比变化率(%)")
