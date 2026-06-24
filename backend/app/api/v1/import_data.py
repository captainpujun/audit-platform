"""
智审慧计 - 数据导入模块路由
支持 Excel 批量导入：凭证、库存商品、进销存台账
prefix = /import
"""
import io
from typing import Optional, List, Dict, Any
from datetime import datetime

import openpyxl
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user
from app.core.response import success_response
from app.core.exceptions import AuditException

router = APIRouter()


# 导入模板列定义（用于校验和映射）
IMPORT_SCHEMAS = {
    "voucher": {
        "label": "凭证导入",
        "required_columns": ["凭证号", "日期", "摘要", "借方金额", "贷方金额"],
        "optional_columns": ["科目编码", "科目名称", "对方单位", "备注"],
        "column_mapping": {
            "凭证号": "voucher_no",
            "日期": "voucher_date",
            "摘要": "summary",
            "借方金额": "debit_amount",
            "贷方金额": "credit_amount",
            "科目编码": "account_code",
            "科目名称": "account_name",
            "对方单位": "counterparty",
            "备注": "remarks",
        },
    },
    "inventory_product": {
        "label": "库存商品导入",
        "required_columns": ["商品编码", "商品名称"],
        "optional_columns": ["品类", "品牌", "规格型号", "单位"],
        "column_mapping": {
            "商品编码": "product_code",
            "商品名称": "product_name",
            "品类": "category",
            "品牌": "brand",
            "规格型号": "specification",
            "单位": "unit",
        },
    },
    "inventory_ledger": {
        "label": "进销存台账导入",
        "required_columns": ["商品编码", "期间", "期末库存_财务口径"],
        "optional_columns": [
            "期初库存_财务口径", "期初库存_业务口径",
            "采购额_分析月", "采购额_前1月", "采购额_前2月",
            "销售额_分析月", "销售额_前1月", "销售额_前2月",
            "销售成本_分析月", "销售成本_前1月", "销售成本_前2月",
            "期末库存_业务口径", "供应商名称", "采购员名称",
        ],
        "column_mapping": {
            "商品编码": "product_code",
            "期间": "period",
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
        },
    },
}


@router.get("/templates", summary="获取导入模板列表")
async def list_import_templates(
    current_user: dict = Depends(get_current_user),
):
    """获取所有可用的导入模板及其列定义"""
    templates = []
    for name, schema in IMPORT_SCHEMAS.items():
        templates.append({
            "name": name,
            "label": schema["label"],
            "required_columns": schema["required_columns"],
            "optional_columns": schema["optional_columns"],
            "total_columns": len(schema["required_columns"]) + len(schema["optional_columns"]),
        })
    return success_response(data=templates)


@router.post("/preview", summary="预览导入数据")
async def preview_import(
    template: str = Form(..., description="导入模板名称"),
    file: UploadFile = File(..., description="Excel文件"),
    sheet_index: int = Form(0, description="工作表索引"),
    current_user: dict = Depends(get_current_user),
):
    """
    预览Excel文件内容：
    1. 解析Excel，识别列头
    2. 校验必填列
    3. 返回前20行预览数据 + 列映射信息
    """
    schema = IMPORT_SCHEMAS.get(template)
    if not schema:
        raise AuditException(message=f"不支持的导入模板: {template}", code=400)

    # 读取Excel文件
    content = await file.read()
    try:
        wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except Exception as e:
        raise AuditException(message=f"无法解析Excel文件: {str(e)}", code=400)

    if sheet_index >= len(wb.sheetnames):
        raise AuditException(message=f"工作表索引{sheet_index}超出范围，共{len(wb.sheetnames)}个表", code=400)

    ws = wb.worksheets[sheet_index]

    # 读取表头（第一行）
    headers = []
    for cell in ws[1]:
        headers.append(str(cell.value).strip() if cell.value else "")

    # 校验必填列
    missing_cols = [col for col in schema["required_columns"] if col not in headers]
    if missing_cols:
        return success_response(data={
            "valid": False,
            "error": f"缺少必填列: {', '.join(missing_cols)}",
            "headers": headers,
            "required": schema["required_columns"],
            "missing": missing_cols,
        })

    # 构建列映射
    col_mapping = {}
    for i, h in enumerate(headers):
        if h in schema["column_mapping"]:
            col_mapping[i] = schema["column_mapping"][h]

    # 读取数据行（最多20行预览）
    preview_rows = []
    total_rows = 0
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        total_rows += 1
        if total_rows <= 20:
            row_data = {}
            for i, value in enumerate(row):
                if i in col_mapping:
                    field_name = col_mapping[i]
                    # 类型转换
                    if field_name in ("debit_amount", "credit_amount", "opening_stock_financial",
                                      "opening_stock_business", "purchases_current", "purchases_prev1",
                                      "purchases_prev2", "sales_current", "sales_prev1", "sales_prev2",
                                      "sales_cost_current", "sales_cost_prev1", "sales_cost_prev2",
                                      "closing_stock_financial", "closing_stock_business",
                                      "quantity", "amount"):
                        try:
                            row_data[field_name] = float(value) if value else 0.0
                        except (ValueError, TypeError):
                            row_data[field_name] = 0.0
                    else:
                        row_data[field_name] = str(value).strip() if value else ""
            preview_rows.append(row_data)

    wb.close()

    return success_response(data={
        "valid": True,
        "sheet_name": ws.title,
        "headers": headers,
        "mapped_fields": list(col_mapping.values()),
        "total_rows": total_rows,
        "preview": preview_rows,
        "column_mapping": {headers[i]: col_mapping[i] for i in col_mapping},
    })


@router.post("/execute", summary="执行数据导入")
async def execute_import(
    template: str = Form(..., description="导入模板名称"),
    file: UploadFile = File(..., description="Excel文件"),
    project_id: int = Form(..., description="项目ID"),
    ledger_id: Optional[int] = Form(None, description="账簿ID（凭证导入必填）"),
    sheet_index: int = Form(0, description="工作表索引"),
    skip_header: bool = Form(True, description="是否跳过表头"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """
    执行数据导入：
    1. 解析Excel
    2. 校验数据
    3. 批量写入数据库
    4. 返回导入统计
    """
    schema = IMPORT_SCHEMAS.get(template)
    if not schema:
        raise AuditException(message=f"不支持的导入模板: {template}", code=400)

    if template == "voucher" and not ledger_id:
        raise AuditException(message="凭证导入需要指定账簿ID", code=400)

    firm_id = current_user.get("firm_id", 1)
    user_id = current_user.get("id") or current_user.get("user_id", 1)

    # 读取Excel
    content = await file.read()
    try:
        wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except Exception as e:
        raise AuditException(message=f"无法解析Excel文件: {str(e)}", code=400)

    ws = wb.worksheets[sheet_index]

    # 读取表头
    headers = []
    for cell in ws[1]:
        headers.append(str(cell.value).strip() if cell.value else "")

    # 校验必填列
    missing_cols = [col for col in schema["required_columns"] if col not in headers]
    if missing_cols:
        raise AuditException(message=f"缺少必填列: {', '.join(missing_cols)}", code=400)

    # 构建列映射
    col_mapping = {}
    for i, h in enumerate(headers):
        if h in schema["column_mapping"]:
            col_mapping[i] = schema["column_mapping"][h]

    # 根据模板类型执行导入
    stats = {"total": 0, "success": 0, "failed": 0, "errors": []}

    if template == "voucher":
        stats = await _import_vouchers(db, ws, col_mapping, firm_id, project_id, ledger_id)
    elif template == "inventory_product":
        stats = await _import_products(db, ws, col_mapping, firm_id, project_id)
    elif template == "inventory_ledger":
        stats = await _import_ledger(db, ws, col_mapping, firm_id, project_id)

    wb.close()

    return success_response(data=stats, message=f"导入完成: {stats['success']}条成功, {stats['failed']}条失败")


async def _import_vouchers(
    db: AsyncSession, ws, col_mapping: dict,
    firm_id: int, project_id: int, ledger_id: int,
) -> dict:
    """批量导入凭证"""
    from app.models.audit_material import Voucher

    stats = {"total": 0, "success": 0, "failed": 0, "errors": []}
    batch = []

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        stats["total"] += 1
        try:
            row_data = {}
            for i, value in enumerate(row):
                if i in col_mapping:
                    field_name = col_mapping[i]
                    if field_name in ("debit_amount", "credit_amount"):
                        row_data[field_name] = float(value) if value else 0.0
                    else:
                        row_data[field_name] = str(value).strip() if value else ""

            # 必填校验
            if not row_data.get("voucher_no") or not row_data.get("summary"):
                stats["failed"] += 1
                stats["errors"].append(f"第{row_idx}行: 凭证号或摘要为空")
                continue

            # 日期处理
            date_val = row_data.get("voucher_date", "")
            if isinstance(date_val, datetime):
                date_val = date_val.strftime("%Y-%m-%d")
            elif not date_val:
                date_val = datetime.now().strftime("%Y-%m-%d")

            voucher = Voucher(
                firm_id=firm_id,
                project_id=project_id,
                ledger_id=ledger_id,
                voucher_no=row_data.get("voucher_no", ""),
                voucher_date=date_val,
                summary=row_data.get("summary", ""),
                debit_amount=row_data.get("debit_amount", 0.0),
                credit_amount=row_data.get("credit_amount", 0.0),
                account_code=row_data.get("account_code"),
                account_name=row_data.get("account_name"),
                counterparty=row_data.get("counterparty"),
                remarks=row_data.get("remarks"),
            )
            batch.append(voucher)
            stats["success"] += 1

            # 每500条刷新一次
            if len(batch) >= 500:
                db.add_all(batch)
                await db.flush()
                batch = []

        except Exception as e:
            stats["failed"] += 1
            stats["errors"].append(f"第{row_idx}行: {str(e)}")

    # 写入剩余
    if batch:
        db.add_all(batch)
        await db.flush()

    return stats


async def _import_products(
    db: AsyncSession, ws, col_mapping: dict,
    firm_id: int, project_id: int,
) -> dict:
    """批量导入库存商品"""
    from app.models.inventory_analysis import InventoryProduct

    stats = {"total": 0, "success": 0, "failed": 0, "errors": []}
    batch = []

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        stats["total"] += 1
        try:
            row_data = {}
            for i, value in enumerate(row):
                if i in col_mapping:
                    field_name = col_mapping[i]
                    row_data[field_name] = str(value).strip() if value else ""

            if not row_data.get("product_code") or not row_data.get("product_name"):
                stats["failed"] += 1
                stats["errors"].append(f"第{row_idx}行: 商品编码或名称为空")
                continue

            product = InventoryProduct(
                project_id=project_id,
                product_code=row_data["product_code"],
                product_name=row_data["product_name"],
                category=row_data.get("category"),
                brand=row_data.get("brand"),
                specification=row_data.get("specification"),
                unit=row_data.get("unit"),
            )
            batch.append(product)
            stats["success"] += 1

            if len(batch) >= 500:
                db.add_all(batch)
                await db.flush()
                batch = []

        except Exception as e:
            stats["failed"] += 1
            stats["errors"].append(f"第{row_idx}行: {str(e)}")

    if batch:
        db.add_all(batch)
        await db.flush()

    return stats


async def _import_ledger(
    db: AsyncSession, ws, col_mapping: dict,
    firm_id: int, project_id: int,
) -> dict:
    """批量导入进销存台账"""
    from sqlalchemy import select
    from app.models.inventory_analysis import InventoryProduct, InventoryLedger

    stats = {"total": 0, "success": 0, "failed": 0, "errors": []}
    batch = []

    # 预加载商品编码→ID映射
    product_map = {}
    prod_result = await db.execute(
        select(InventoryProduct.product_code, InventoryProduct.id).where(
            InventoryProduct.project_id == project_id
        )
    )
    for code, pid in prod_result.all():
        product_map[code] = pid

    numeric_fields = {
        "opening_stock_financial", "opening_stock_business",
        "purchases_current", "purchases_prev1", "purchases_prev2",
        "sales_current", "sales_prev1", "sales_prev2",
        "sales_cost_current", "sales_cost_prev1", "sales_cost_prev2",
        "closing_stock_financial", "closing_stock_business",
    }

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        stats["total"] += 1
        try:
            row_data = {}
            for i, value in enumerate(row):
                if i in col_mapping:
                    field_name = col_mapping[i]
                    if field_name in numeric_fields:
                        try:
                            row_data[field_name] = float(value) if value else 0.0
                        except (ValueError, TypeError):
                            row_data[field_name] = 0.0
                    else:
                        row_data[field_name] = str(value).strip() if value else ""

            product_code = row_data.get("product_code", "")
            period = row_data.get("period", "")

            if not product_code or not period:
                stats["failed"] += 1
                stats["errors"].append(f"第{row_idx}行: 商品编码或期间为空")
                continue

            # 查找商品ID
            product_id = product_map.get(product_code)
            if not product_id:
                stats["failed"] += 1
                stats["errors"].append(f"第{row_idx}行: 商品编码'{product_code}'不存在，请先导入商品")
                continue

            ledger = InventoryLedger(
                project_id=project_id,
                product_id=product_id,
                period=period,
                opening_stock_financial=row_data.get("opening_stock_financial", 0.0),
                opening_stock_business=row_data.get("opening_stock_business", 0.0),
                purchases_current=row_data.get("purchases_current", 0.0),
                purchases_prev1=row_data.get("purchases_prev1", 0.0),
                purchases_prev2=row_data.get("purchases_prev2", 0.0),
                sales_current=row_data.get("sales_current", 0.0),
                sales_prev1=row_data.get("sales_prev1", 0.0),
                sales_prev2=row_data.get("sales_prev2", 0.0),
                sales_cost_current=row_data.get("sales_cost_current", 0.0),
                sales_cost_prev1=row_data.get("sales_cost_prev1", 0.0),
                sales_cost_prev2=row_data.get("sales_cost_prev2", 0.0),
                closing_stock_financial=row_data.get("closing_stock_financial", 0.0),
                closing_stock_business=row_data.get("closing_stock_business", 0.0),
                supplier_name=row_data.get("supplier_name"),
                buyer_name=row_data.get("buyer_name"),
            )
            batch.append(ledger)
            stats["success"] += 1

            if len(batch) >= 500:
                db.add_all(batch)
                await db.flush()
                batch = []

        except Exception as e:
            stats["failed"] += 1
            stats["errors"].append(f"第{row_idx}行: {str(e)}")

    if batch:
        db.add_all(batch)
        await db.flush()

    return stats
