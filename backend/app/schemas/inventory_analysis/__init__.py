"""
智审慧计 - 库存分析 Schema
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 商品基础信息 ====================

class InventoryProductBase(BaseModel):
    product_code: str = Field(..., max_length=50, description="商品编码")
    product_name: str = Field(..., max_length=200, description="商品名称")
    category: Optional[str] = Field(None, max_length=100, description="品类")
    brand: Optional[str] = Field(None, max_length=100, description="品牌")
    specification: Optional[str] = Field(None, max_length=200, description="规格型号")
    unit: Optional[str] = Field(None, max_length=20, description="单位")


class InventoryProductCreate(InventoryProductBase):
    project_id: int = Field(..., description="审计项目ID")


class InventoryProductUpdate(BaseModel):
    product_name: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    specification: Optional[str] = None
    unit: Optional[str] = None


class InventoryProductResponse(InventoryProductBase):
    id: int
    project_id: int
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 进销存台账 ====================

class InventoryLedgerBase(BaseModel):
    product_id: int = Field(..., description="商品ID")
    period: str = Field(..., max_length=7, description="期间(YYYY-MM)")
    opening_stock_financial: Optional[float] = Field(0, description="期初库存_财务口径")
    opening_stock_business: Optional[float] = Field(0, description="期初库存_业务口径")
    purchases_current: Optional[float] = Field(0, description="采购额_分析月")
    purchases_prev1: Optional[float] = Field(0, description="采购额_前1月")
    purchases_prev2: Optional[float] = Field(0, description="采购额_前2月")
    sales_current: Optional[float] = Field(0, description="销售额_分析月")
    sales_prev1: Optional[float] = Field(0, description="销售额_前1月")
    sales_prev2: Optional[float] = Field(0, description="销售额_前2月")
    sales_cost_current: Optional[float] = Field(0, description="销售成本_分析月")
    sales_cost_prev1: Optional[float] = Field(0, description="销售成本_前1月")
    sales_cost_prev2: Optional[float] = Field(0, description="销售成本_前2月")
    closing_stock_financial: Optional[float] = Field(0, description="期末库存_财务口径")
    closing_stock_business: Optional[float] = Field(0, description="期末库存_业务口径")
    supplier_name: Optional[str] = Field(None, max_length=200, description="供应商名称")
    buyer_name: Optional[str] = Field(None, max_length=100, description="采购员名称")


class InventoryLedgerCreate(InventoryLedgerBase):
    project_id: int = Field(..., description="审计项目ID")


class InventoryLedgerResponse(InventoryLedgerBase):
    id: int
    project_id: int
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 效期明细 ====================

class InventoryExpiryBase(BaseModel):
    product_id: int = Field(..., description="商品ID")
    period: str = Field(..., max_length=7, description="期间(YYYY-MM)")
    batch_no: Optional[str] = Field(None, max_length=50, description="批次号")
    expiry_date: Optional[str] = Field(None, max_length=20, description="失效日期")
    quantity: Optional[float] = Field(0, description="数量")
    amount: Optional[float] = Field(0, description="金额")
    supplier_name: Optional[str] = Field(None, max_length=200, description="供应商名称")
    supplier_returnable: Optional[bool] = Field(False, description="供应商可退换货")


class InventoryExpiryCreate(InventoryExpiryBase):
    project_id: int = Field(..., description="审计项目ID")


class InventoryExpiryResponse(InventoryExpiryBase):
    id: int
    project_id: int
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 分析结果 ====================

class InventoryAnalysisResultResponse(BaseModel):
    id: int
    project_id: int
    product_id: int
    period: str
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    category: Optional[str] = None
    stock_rank: Optional[int] = None
    opening_stock: Optional[float] = None
    closing_stock_financial: Optional[float] = None
    closing_stock_business: Optional[float] = None
    stock_diff: Optional[float] = None
    stock_diff_flag: Optional[str] = None
    expiry_segment: Optional[str] = None
    months_to_expiry: Optional[float] = None
    depreciation_amount: Optional[float] = None
    depreciation_rate: Optional[float] = None
    supplier_deductible: Optional[float] = None
    net_depreciation: Optional[float] = None
    turnover_type: Optional[str] = None
    turnover_days: Optional[float] = None
    stock_share: Optional[float] = None
    purchases_current: Optional[float] = None
    purchases_prev1: Optional[float] = None
    purchases_prev2: Optional[float] = None
    sales_cost_current: Optional[float] = None
    sales_cost_prev1: Optional[float] = None
    sales_cost_prev2: Optional[float] = None
    is_near_expiry_top: Optional[bool] = None
    is_slow_moving_top: Optional[bool] = None

    # V2新增字段
    sales_current: Optional[float] = None
    sales_prev1: Optional[float] = None
    sales_prev2: Optional[float] = None
    sales_prev3: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None
    yoy_change: Optional[float] = None
    mom_change: Optional[float] = None
    supplier_name: Optional[str] = None
    buyer_name: Optional[str] = None

    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ==================== 看板专用 ====================

class InventoryDashboardKPI(BaseModel):
    total_products: int = 0
    total_closing_stock_financial: float = 0
    total_stock_diff: float = 0
    total_net_depreciation: float = 0
    avg_turnover_days: Optional[float] = None
    no_sales_count: int = 0
    near_expiry_count: int = 0


class CategoryDistribution(BaseModel):
    category: str
    total_closing_stock: float = 0
    product_count: int = 0


class TurnoverDistribution(BaseModel):
    turnover_type: str
    product_count: int = 0
    total_stock: float = 0


class ExpiryDistribution(BaseModel):
    expiry_segment: str
    total_net_depreciation: float = 0
    product_count: int = 0


class InventoryDashboardData(BaseModel):
    kpi: InventoryDashboardKPI
    category_distribution: List[CategoryDistribution] = []
    turnover_distribution: List[TurnoverDistribution] = []
    expiry_distribution: List[ExpiryDistribution] = []


# ==================== 上传响应 ====================

class ExcelUploadResponse(BaseModel):
    total_rows: int = 0
    success_rows: int = 0
    error_rows: int = 0
    errors: List[str] = []


class CalculateRequest(BaseModel):
    project_id: int = Field(..., description="项目ID")
    period: str = Field(..., description="期间(YYYY-MM)")
    top_n: int = Field(10, description="TOP产品数量")


# ==================== V2专用Schema ====================

class V2CalculateRequest(BaseModel):
    project_id: int = Field(..., description="项目ID")
    period: str = Field(..., description="分析期间(YYYY-MM)")
    periods_range: int = Field(6, description="历史期间范围(月数)")
    top_n: int = Field(10, description="TOP产品数量")


class V2CompanyKPI(BaseModel):
    """公司层核心KPI卡片（含同比）"""
    total_products: int = 0
    total_closing_stock: float = 0
    total_sales: float = 0
    total_purchases: float = 0
    avg_turnover_days: Optional[float] = None
    avg_inventory_sales_ratio: Optional[float] = None
    no_sales_count: int = 0
    near_expiry_count: int = 0
    # 同比
    yoy_stock_change: Optional[float] = None
    yoy_sales_change: Optional[float] = None


class V2CategoryRow(BaseModel):
    """分品类数据总览行"""
    category: str
    stock_balance: float = 0
    stock_ratio: float = 0
    sales_amount: float = 0
    turnover_days: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None
    yoy_stock_change: Optional[float] = None
    mom_stock_change: Optional[float] = None


class V2TrendPoint(BaseModel):
    """趋势数据点"""
    period: str
    stock_balance: float = 0
    sales_amount: float = 0
    turnover_days: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None


class V2InsightItem(BaseModel):
    """分析结论项"""
    type: str = Field(..., description="结论类型: risk/warning/info")
    title: str
    description: str
    action: Optional[str] = None


class V2CompanyInsights(BaseModel):
    """公司分析结论"""
    insights: List[V2InsightItem] = []


class V2SupplierRow(BaseModel):
    """供应商维度总览行"""
    supplier_name: str
    total_stock_balance: float = 0
    total_stock_count: int = 0
    avg_turnover_days: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None
    total_expired_amount: float = 0
    total_near_expiry_amount: float = 0
    avg_sales_3m: float = 0


class V2SupplierBacklog(BaseModel):
    """供应商库存积压TOP"""
    supplier_name: str
    stock_balance: float = 0
    inventory_sales_ratio: Optional[float] = None
    sku_count: int = 0


class V2SupplierAbnormalAge(BaseModel):
    """供应商异常库龄TOP"""
    supplier_name: str
    expired_amount: float = 0
    near_expiry_amount: float = 0
    total_abnormal: float = 0


class V2SupplierHotSelling(BaseModel):
    """供应商畅销备货TOP"""
    supplier_name: str
    avg_sales_3m: float = 0
    stock_balance: float = 0
    inventory_sales_ratio: Optional[float] = None


class V2BuyerPerformance(BaseModel):
    """采购员业绩评估"""
    buyer_name: str
    total_stock_balance: float = 0
    total_sku_count: int = 0
    avg_turnover_days: Optional[float] = None
    no_sales_count: int = 0
    expired_count: int = 0
    near_expiry_count: int = 0
    turnover_score: Optional[float] = None
    expiry_score: Optional[float] = None
    stocking_score: Optional[float] = None
    total_score: Optional[float] = None


class V2SkuTop(BaseModel):
    """SKU TOP行"""
    product_id: int
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    category: Optional[str] = None
    supplier_name: Optional[str] = None
    closing_stock: float = 0
    sales_amount: float = 0
    turnover_days: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None
    months_to_expiry: Optional[float] = None
    stock_diff: Optional[float] = None


class V2SkuTops(BaseModel):
    """SKU各类TOP10集合"""
    best_selling: List[V2SkuTop] = []
    slow_moving: List[V2SkuTop] = []
    near_expiry: List[V2SkuTop] = []
    stock_diff: List[V2SkuTop] = []


class V2SupplierSummaryResponse(BaseModel):
    id: int
    project_id: int
    period: str
    supplier_name: str
    total_stock_balance: Optional[float] = None
    total_stock_count: Optional[int] = None
    avg_turnover_days: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None
    total_expired_amount: Optional[float] = None
    total_near_expiry_amount: Optional[float] = None
    avg_sales_3m: Optional[float] = None
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class V2BuyerSummaryResponse(BaseModel):
    id: int
    project_id: int
    period: str
    buyer_name: str
    total_stock_balance: Optional[float] = None
    total_sku_count: Optional[int] = None
    avg_turnover_days: Optional[float] = None
    no_sales_count: Optional[int] = None
    expired_count: Optional[int] = None
    near_expiry_count: Optional[int] = None
    turnover_score: Optional[float] = None
    expiry_score: Optional[float] = None
    stocking_score: Optional[float] = None
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class V2PeriodComparisonResponse(BaseModel):
    id: int
    project_id: int
    period: str
    product_id: int
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    category: Optional[str] = None
    supplier_name: Optional[str] = None
    buyer_name: Optional[str] = None
    closing_stock_financial: Optional[float] = None
    sales_current: Optional[float] = None
    sales_cost_current: Optional[float] = None
    turnover_days: Optional[float] = None
    inventory_sales_ratio: Optional[float] = None
    yoy_stock_change: Optional[float] = None
    mom_stock_change: Optional[float] = None
    yoy_sales_change: Optional[float] = None
    mom_sales_change: Optional[float] = None
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
