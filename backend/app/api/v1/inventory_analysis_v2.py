"""
智审慧计 - 库存分析V2 API路由
多期对比、供应商分析、采购员业绩、核心SKU分析
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.response import success_response, page_response
from app.db.session import get_core_session
from app.core.security import get_current_user
from app.services.inventory_analysis import v2_inventory_analysis_service

router = APIRouter()


# ==================== V2增强计算 ====================

@router.post("/calculate", summary="V2增强计算（含同环比/供应商/采购员/SKU聚合）")
async def calculate_v2(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="分析期间(YYYY-MM)"),
    periods_range: int = Query(6, description="历史期间范围(月数)"),
    top_n: int = Query(10, description="TOP产品数量"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    result = await v2_inventory_analysis_service.calculate_v2(
        db, project_id, period, periods_range, top_n
    )
    return success_response(data=result, message="V2计算完成")


# ==================== 整体概览 ====================

@router.get("/overview/kpi", summary="公司层核心KPI卡片（含同比）")
async def get_company_kpi(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_company_kpi(db, project_id, period)
    return success_response(data=data)


# ==================== 模块1: 公司整体层 ====================

@router.get("/company/overview", summary="数据总览：分品类库存余额及同环比")
async def get_company_overview(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_company_overview(db, project_id, period)
    return success_response(data=data)


@router.get("/company/trend", summary="趋势分析：近N月库存/销售/周转趋势")
async def get_company_trend(
    project_id: int = Query(..., description="项目ID"),
    months: int = Query(6, ge=1, le=24, description="趋势月数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_company_trend(db, project_id, months)
    return success_response(data=data)


@router.get("/company/insights", summary="分析结论：问题洞察 + 行动项")
async def get_company_insights(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_company_insights(db, project_id, period)
    return success_response(data=data)


# ==================== 模块2: 供应商分析 ====================

@router.get("/supplier/overview", summary="供应商维度库存数据总览")
async def get_supplier_overview(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_supplier_overview(db, project_id, period)
    return success_response(data=data)


@router.get("/supplier/backlog", summary="库存积压：库销比>3且余额TOP10")
async def get_supplier_backlog(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_supplier_backlog(db, project_id, period)
    return success_response(data=data)


@router.get("/supplier/abnormal-age", summary="异常库龄：过期+六个月TOP10")
async def get_supplier_abnormal_age(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_supplier_abnormal_age(db, project_id, period)
    return success_response(data=data)


@router.get("/supplier/hot-selling", summary="畅销备货：近3月平均销售TOP10")
async def get_supplier_hot_selling(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_supplier_hot_selling(db, project_id, period)
    return success_response(data=data)


@router.get("/supplier/trend", summary="单供应商库存趋势")
async def get_supplier_trend(
    project_id: int = Query(..., description="项目ID"),
    supplier_name: str = Query(..., description="供应商名称"),
    months: int = Query(6, ge=1, le=24, description="趋势月数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_supplier_trend(
        db, project_id, supplier_name, months
    )
    return success_response(data=data)


# ==================== 模块3: 采购员业绩 ====================

@router.get("/buyer/performance", summary="采购员业绩评估（含评分）")
async def get_buyer_performance(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_buyer_performance(db, project_id, period)
    return success_response(data=data)


# ==================== 模块4: 核心SKU ====================

@router.get("/sku/tops", summary="SKU各类TOP10集合")
async def get_sku_tops(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    top_n: int = Query(10, ge=1, le=50, description="TOP数量"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_sku_tops(db, project_id, period, top_n)
    return success_response(data=data)


@router.get("/sku/trend", summary="单SKU库存趋势")
async def get_sku_trend(
    project_id: int = Query(..., description="项目ID"),
    product_id: int = Query(..., description="商品ID"),
    months: int = Query(6, ge=1, le=24, description="趋势月数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await v2_inventory_analysis_service.get_sku_trend(
        db, project_id, product_id, months
    )
    return success_response(data=data)


# ==================== 期间对比明细 ====================

@router.get("/comparison/list", summary="期间对比明细列表")
async def get_period_comparison_list(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    items, total = await v2_inventory_analysis_service.get_period_comparison_list(
        db, project_id, period, page, page_size, keyword
    )
    return page_response(
        data=[item.to_dict() for item in items],
        total=total, page=page, page_size=page_size,
    )
