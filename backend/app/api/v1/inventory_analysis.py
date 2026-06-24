"""
智审慧计 - 库存分析 API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.services.inventory_analysis import (
    inventory_product_service,
    inventory_ledger_service,
    inventory_expiry_service,
    inventory_analysis_service,
)

router = APIRouter()


# ==================== 源数据管理 ====================

@router.get("/source/products", summary="查询商品基础信息")
async def list_products(
    project_id: int = Query(..., description="项目ID"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    items, total = await inventory_product_service.get_list(db, project_id, page, page_size, keyword)
    return page_response(
        data=[item.to_dict() for item in items],
        total=total, page=page, page_size=page_size
    )


@router.post("/source/upload-products", summary="上传商品基础信息Excel")
async def upload_products(
    project_id: int = Form(..., description="项目ID"),
    file: UploadFile = File(..., description="Excel文件"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """上传商品基础信息Excel，解析并导入数据库"""
    import openpyxl
    from io import BytesIO

    if not file.filename.endswith(('.xlsx', '.xls')):
        raise AuditException(message="仅支持xlsx/xls格式文件")

    content = await file.read()
    wb = openpyxl.load_workbook(BytesIO(content), read_only=True)
    ws = wb.active

    headers = [cell.value for cell in ws[1]]
    header_map = {
        "商品编码": "product_code", "商品名称": "product_name",
        "品类": "category", "品牌": "brand",
        "规格型号": "specification", "单位": "unit",
    }

    col_indices = {}
    for idx, h in enumerate(headers):
        if h and h in header_map:
            col_indices[header_map[h]] = idx

    if "product_code" not in col_indices or "product_name" not in col_indices:
        raise AuditException(message="Excel必须包含'商品编码'和'商品名称'列")

    items = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[col_indices.get("product_code", 0)]:
            continue
        item = {}
        for field, idx in col_indices.items():
            item[field] = row[idx] if row[idx] is not None else None
        items.append(item)

    wb.close()

    success_count, error_count, errors = await inventory_product_service.batch_create(db, project_id, items)
    return success_response(data={
        "total_rows": len(items),
        "success_rows": success_count,
        "error_rows": error_count,
        "errors": errors[:10],
    })


@router.post("/source/upload-ledger", summary="上传进销存数据Excel")
async def upload_ledger(
    project_id: int = Form(..., description="项目ID"),
    period: str = Form(..., description="期间(YYYY-MM)"),
    file: UploadFile = File(..., description="Excel文件"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """上传进销存数据Excel"""
    import openpyxl
    from io import BytesIO

    if not file.filename.endswith(('.xlsx', '.xls')):
        raise AuditException(message="仅支持xlsx/xls格式文件")

    content = await file.read()
    wb = openpyxl.load_workbook(BytesIO(content), read_only=True)
    ws = wb.active

    headers = [cell.value for cell in ws[1]]
    header_map = {
        "商品编码": "product_code",
        "期初库存_财务口径": "opening_stock_financial",
        "期初库存_业务口径": "opening_stock_business",
        "采购额_分析月": "purchases_current",
        "采购额_前1月": "purchases_prev1",
        "采购额_前2月": "purchases_prev2",
        "销售额_分析月": "sales_current",
        "销售额_前1月": "sales_prev1",
        "销售额_前2月": "sales_prev2",
        "销售成本_分析月": "sales_cost_current",
        "销售成本_前1月": "sales_cost_prev1",
        "销售成本_前2月": "sales_cost_prev2",
        "期末库存_财务口径": "closing_stock_financial",
        "期末库存_业务口径": "closing_stock_business",
        "供应商名称": "supplier_name",
        "采购员名称": "buyer_name",
    }

    col_indices = {}
    for idx, h in enumerate(headers):
        if h and h in header_map:
            col_indices[header_map[h]] = idx

    if "product_code" not in col_indices:
        raise AuditException(message="Excel必须包含'商品编码'列")

    # 获取商品ID映射
    products_stmt = await inventory_product_service.get_list(db, project_id, 1, 10000)
    product_map = {p.product_code: p.id for p in products_stmt[0]}

    items = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[col_indices.get("product_code", 0)]:
            continue
        product_code = row[col_indices["product_code"]]
        product_id = product_map.get(product_code)
        if not product_id:
            continue

        item = {"product_id": product_id, "period": period}
        for field, idx in col_indices.items():
            item[field] = row[idx] if row[idx] is not None else 0
        items.append(item)

    wb.close()

    success_count, error_count, errors = await inventory_ledger_service.batch_create(db, project_id, items)
    return success_response(data={
        "total_rows": len(items),
        "success_rows": success_count,
        "error_rows": error_count,
        "errors": errors[:10],
    })


@router.post("/source/upload-expiry", summary="上传效期数据Excel")
async def upload_expiry(
    project_id: int = Form(..., description="项目ID"),
    period: str = Form(..., description="期间(YYYY-MM)"),
    file: UploadFile = File(..., description="Excel文件"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """上传效期数据Excel"""
    import openpyxl
    from io import BytesIO

    if not file.filename.endswith(('.xlsx', '.xls')):
        raise AuditException(message="仅支持xlsx/xls格式文件")

    content = await file.read()
    wb = openpyxl.load_workbook(BytesIO(content), read_only=True)
    ws = wb.active

    headers = [cell.value for cell in ws[1]]
    header_map = {
        "商品编码": "product_code", "批次号": "batch_no",
        "失效日期": "expiry_date", "数量": "quantity",
        "金额": "amount", "供应商名称": "supplier_name",
        "供应商可退换货": "supplier_returnable",
    }

    col_indices = {}
    for idx, h in enumerate(headers):
        if h and h in header_map:
            col_indices[header_map[h]] = idx

    if "product_code" not in col_indices:
        raise AuditException(message="Excel必须包含'商品编码'列")

    products_stmt = await inventory_product_service.get_list(db, project_id, 1, 10000)
    product_map = {p.product_code: p.id for p in products_stmt[0]}

    items = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[col_indices.get("product_code", 0)]:
            continue
        product_code = row[col_indices["product_code"]]
        product_id = product_map.get(product_code)
        if not product_id:
            continue

        item = {"product_id": product_id, "period": period}
        for field, idx in col_indices.items():
            val = row[idx] if row[idx] is not None else None
            if field == "supplier_returnable":
                val = True if val and str(val).strip() in ("是", "1", "TRUE", "true", "True") else False
            item[field] = val
        items.append(item)

    wb.close()

    success_count, error_count, errors = await inventory_expiry_service.batch_create(db, project_id, items)
    return success_response(data={
        "total_rows": len(items),
        "success_rows": success_count,
        "error_rows": error_count,
        "errors": errors[:10],
    })


@router.get("/source/ledger", summary="查询进销存数据")
async def list_ledger(
    project_id: int = Query(..., description="项目ID"),
    period: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    items, total = await inventory_ledger_service.get_list(db, project_id, period, page, page_size)
    return page_response(
        data=[item.to_dict() for item in items],
        total=total, page=page, page_size=page_size
    )


@router.get("/source/expiry", summary="查询效期数据")
async def list_expiry(
    project_id: int = Query(..., description="项目ID"),
    period: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    items, total = await inventory_expiry_service.get_list(db, project_id, period, page, page_size)
    return page_response(
        data=[item.to_dict() for item in items],
        total=total, page=page, page_size=page_size
    )


@router.put("/source/supplier-returnable", summary="更新供应商退换货标记")
async def update_supplier_returnable(
    expiry_id: int = Query(..., description="效期记录ID"),
    supplier_returnable: bool = Query(..., description="是否可退换货"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    from sqlalchemy import select
    from app.models.inventory_analysis import InventoryExpiry

    stmt = select(InventoryExpiry).where(InventoryExpiry.id == expiry_id, InventoryExpiry.status == 1)
    result = await db.execute(stmt)
    expiry = result.scalar_one_or_none()
    if not expiry:
        raise AuditException(message="效期记录不存在", code=404)

    expiry.supplier_returnable = supplier_returnable
    await db.flush()
    return success_response(message="更新成功")


# ==================== 计算与分析 ====================

@router.post("/calculate", summary="触发库存分析计算")
async def calculate_analysis(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    top_n: int = Query(10, description="TOP产品数量"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    result = await inventory_analysis_service.calculate(db, project_id, period, top_n)
    return success_response(data=result, message="计算完成")


@router.get("/summary", summary="获取汇总统计数据")
async def get_summary(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    data = await inventory_analysis_service.get_summary(db, project_id, period)
    return success_response(data=data)


@router.get("/detail", summary="获取明细计算结果")
async def get_detail(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    turnover_type: Optional[str] = None,
    expiry_segment: Optional[str] = None,
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    items, total = await inventory_analysis_service.get_detail_list(
        db, project_id, period, page, page_size, turnover_type, expiry_segment, keyword
    )
    return page_response(
        data=[item.to_dict() for item in items],
        total=total, page=page, page_size=page_size
    )


@router.get("/top/near-expiry", summary="获取近效期TOP产品")
async def get_near_expiry_top(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    from sqlalchemy import select
    from app.models.inventory_analysis import InventoryAnalysisResult

    stmt = select(InventoryAnalysisResult).where(
        InventoryAnalysisResult.project_id == project_id,
        InventoryAnalysisResult.period == period,
        InventoryAnalysisResult.is_near_expiry_top == True,
        InventoryAnalysisResult.status == 1,
    ).order_by(InventoryAnalysisResult.net_depreciation.desc())
    result = await db.execute(stmt)
    items = result.scalars().all()
    return success_response(data=[item.to_dict() for item in items])


@router.get("/top/slow-moving", summary="获取慢周转TOP产品")
async def get_slow_moving_top(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    from sqlalchemy import select
    from app.models.inventory_analysis import InventoryAnalysisResult

    stmt = select(InventoryAnalysisResult).where(
        InventoryAnalysisResult.project_id == project_id,
        InventoryAnalysisResult.period == period,
        InventoryAnalysisResult.is_slow_moving_top == True,
        InventoryAnalysisResult.status == 1,
    ).order_by(InventoryAnalysisResult.turnover_days.desc())
    result = await db.execute(stmt)
    items = result.scalars().all()
    return success_response(data=[item.to_dict() for item in items])


@router.get("/export", summary="导出分析结果Excel")
async def export_analysis(
    project_id: int = Query(..., description="项目ID"),
    period: str = Query(..., description="期间(YYYY-MM)"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """导出库存分析结果为Excel"""
    import openpyxl
    from io import BytesIO
    from fastapi.responses import StreamingResponse
    from sqlalchemy import select
    from app.models.inventory_analysis import InventoryAnalysisResult

    stmt = select(InventoryAnalysisResult).where(
        InventoryAnalysisResult.project_id == project_id,
        InventoryAnalysisResult.period == period,
        InventoryAnalysisResult.status == 1,
    ).order_by(InventoryAnalysisResult.stock_rank.asc())
    result = await db.execute(stmt)
    items = result.scalars().all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "库存分析明细"

    headers = [
        "排名", "商品编码", "商品名称", "品类", "期间",
        "期初库存", "期末库存_财务", "期末库存_业务", "差异", "差异标记",
        "效期分段", "距过期月数", "跌价计提", "供应商可扣", "净跌价",
        "周转类型", "周转天数", "库存占比(%)",
        "采购额_分析月", "采购额_前1月", "采购额_前2月",
        "销售成本_分析月", "销售成本_前1月", "销售成本_前2月",
    ]
    ws.append(headers)

    for item in items:
        ws.append([
            item.stock_rank, item.product_code, item.product_name, item.category, item.period,
            item.opening_stock, item.closing_stock_financial, item.closing_stock_business,
            item.stock_diff, item.stock_diff_flag,
            item.expiry_segment, item.months_to_expiry,
            item.depreciation_amount, item.supplier_deductible, item.net_depreciation,
            item.turnover_type, item.turnover_days, item.stock_share,
            item.purchases_current, item.purchases_prev1, item.purchases_prev2,
            item.sales_cost_current, item.sales_cost_prev1, item.sales_cost_prev2,
        ])

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    wb.close()

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=inventory_analysis_{period}.xlsx"}
    )
