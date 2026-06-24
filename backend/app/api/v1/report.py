"""
智审慧计 - 报告生成模块路由
包含：报告模板管理、报告生成、报告管理与导出
"""
import json
from typing import Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session, get_ai_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response, error_response
from app.core.exceptions import AuditException
from app.schemas.report import (
    ReportTemplateCreate,
    ReportTemplateUpdate,
    GeneratedReportCreate,
)
from app.services.report import (
    report_template_service,
    report_generator,
    generated_report_service,
    BUILTIN_VARIABLES,
    REPORT_STATUS_LABELS,
    TEMPLATE_TYPE_LABELS,
)

router = APIRouter()


# ==================== 报告模板管理 ====================

@router.get("/templates", summary="报告模板列表")
async def list_templates(
    type: Optional[str] = Query(None, description="模板类型"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取报告模板列表（分页）"""
    firm_id = current_user.get("firm_id", 1)
    templates, total = await report_template_service.get_list(
        db, firm_id=firm_id, page=page, page_size=page_size, type=type,
    )
    return page_response(
        data=[t.to_dict() for t in templates],
        total=total, page=page, page_size=page_size,
    )


@router.get("/templates/types", summary="模板类型列表")
async def list_template_types(
    current_user: dict = Depends(get_current_user),
):
    """获取支持的模板类型列表"""
    types = [
        {"value": key, "label": label}
        for key, label in TEMPLATE_TYPE_LABELS.items()
    ]
    return success_response(data=types)


@router.get("/templates/{template_id}", summary="模板详情")
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取报告模板详情"""
    template = await report_template_service.get_by_id(db, template_id)
    if not template:
        raise AuditException(message="报告模板不存在", code=404)
    return success_response(data=template.to_dict())


@router.post("/templates", summary="创建报告模板")
async def create_template(
    data: ReportTemplateCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["report:template:manage"])),
):
    """创建报告模板"""
    template = await report_template_service.create(db, data)
    return success_response(data=template.to_dict(), message="报告模板创建成功")


@router.put("/templates/{template_id}", summary="更新报告模板")
async def update_template(
    template_id: int,
    data: ReportTemplateUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["report:template:manage"])),
):
    """更新报告模板"""
    template = await report_template_service.update(db, template_id, data)
    if not template:
        raise AuditException(message="报告模板不存在", code=404)
    return success_response(data=template.to_dict(), message="报告模板更新成功")


@router.delete("/templates/{template_id}", summary="删除报告模板")
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["report:template:manage"])),
):
    """删除报告模板（内置模板不可删除）"""
    success = await report_template_service.delete(db, template_id)
    if not success:
        raise AuditException(message="报告模板不存在或为内置模板，无法删除", code=400)
    return success_response(message="报告模板删除成功")


@router.get("/templates/{template_id}/preview", summary="模板预览")
async def preview_template(
    template_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """预览模板：使用示例数据渲染模板"""
    template = await report_template_service.get_by_id(db, template_id)
    if not template:
        raise AuditException(message="报告模板不存在", code=404)

    # 获取模板类型的示例变量
    variables = BUILTIN_VARIABLES.get(template.type, {})
    example_data = {}
    for var_name, description in variables.items():
        if var_name == "ai_summary":
            example_data[var_name] = "[AI生成的摘要将显示在此处]"
        elif var_name == "generated_date":
            example_data[var_name] = "2026-01-01 00:00:00"
        elif "amount" in var_name or "balance" in var_name or "total" in var_name or "score" in var_name or "count" in var_name:
            example_data[var_name] = "1,234,567.89"
        elif "list" in var_name or "distribution" in var_name or "factors" in var_name or "measures" in var_name:
            example_data[var_name] = "[数据列表]"
        else:
            example_data[var_name] = f"[{description}]"

    rendered_html = report_generator.render_html(
        template_html=template.content_template,
        data=example_data,
        ai_summary="[AI生成的摘要将显示在此处]",
    )

    return success_response(data={
        "template_id": template.id,
        "template_name": template.name,
        "variables": variables,
        "preview_html": rendered_html,
    })


# ==================== 报告生成 ====================

@router.post("/generate", summary="生成报告")
async def generate_report(
    data: GeneratedReportCreate,
    db_core: AsyncSession = Depends(get_core_session),
    db_ai: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """
    生成报告:
    1. 读取模板
    2. 调用AI生成摘要
    3. 渲染HTML
    4. 存入数据库
    """
    # 获取模板
    template = await report_template_service.get_by_id(db_core, data.template_id)
    if not template:
        raise AuditException(message="报告模板不存在", code=404)
    if template.status == 0:
        raise AuditException(message="模板已禁用，无法生成报告", code=400)

    user_id = current_user.get("id") or current_user.get("user_id")
    firm_id = current_user.get("firm_id", 1)

    report = await report_generator.generate(
        db_ai=db_ai,
        template=template,
        data_context=data.data_context,
        firm_id=firm_id,
        user_id=user_id,
        project_id=data.project_id,
        title=data.title,
        ai_model=data.ai_model or "gpt-4o",
        output_format=data.format,
    )

    return success_response(data=report.to_dict(), message="报告生成成功")


@router.get("/generate/auto-data/{template_type}", summary="自动填充报告数据")
async def get_auto_data(
    template_type: str,
    project_id: Optional[int] = Query(None, description="项目ID"),
    period: Optional[str] = Query(None, description="期间（如2025-06）"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """
    根据模板类型自动从数据库拉取相关数据，用于填充报告数据上下文。
    用户无需手动编写JSON，系统自动聚合计算。
    """
    firm_id = current_user.get("firm_id", 1)
    data = await _build_auto_data(db, template_type, firm_id, project_id, period)
    return success_response(data=data)


async def _build_auto_data(
    db: AsyncSession, template_type: str, firm_id: int,
    project_id: Optional[int] = None, period: Optional[str] = None,
) -> dict:
    """根据模板类型从数据库聚合数据"""
    from datetime import datetime
    from sqlalchemy import select, func
    from app.models.inventory_analysis import (
        InventoryProduct, InventoryLedger, InventoryAnalysisResult,
        InventorySummary,
    )
    from app.models.audit_project import AuditProject, Client
    from app.models.audit_material import Voucher
    from app.models.audit_workpaper import Workpaper
    from app.models.alert import AlertRecord

    now = datetime.now()
    default_period = period or now.strftime("%Y-%m")

    if template_type == "inventory_monthly":
        # 库存月度分析 — 聚合库存数据
        # 1) 商品数
        prod_q = select(func.count(InventoryProduct.id)).where(
            InventoryProduct.firm_id == firm_id
        )
        if project_id:
            prod_q = prod_q.where(InventoryProduct.project_id == project_id)
        prod_count = (await db.execute(prod_q)).scalar() or 0

        # 2) 台账汇总
        ledger_q = select(
            func.sum(InventoryLedger.closing_stock).label("total_stock"),
            func.sum(InventoryLedger.sales).label("total_sales"),
            func.sum(InventoryLedger.purchases).label("total_purchases"),
            func.count(InventoryLedger.id).label("ledger_count"),
        ).where(InventoryLedger.firm_id == firm_id)
        if project_id:
            ledger_q = ledger_q.where(InventoryLedger.project_id == project_id)
        if period:
            ledger_q = ledger_q.where(InventoryLedger.period == period)
        ledger_row = (await db.execute(ledger_q)).first()

        total_stock = float(ledger_row.total_stock or 0)
        total_sales = float(ledger_row.total_sales or 0)
        total_purchases = float(ledger_row.total_purchases or 0)
        turnover_days = round(total_stock / (total_sales / 30), 1) if total_sales > 0 else 0

        # 3) 分析结果（过期/近效期）
        ar_q = select(
            func.sum(InventoryAnalysisResult.expired_amount).label("expired"),
            func.sum(InventoryAnalysisResult.near_expiry_amount).label("near_expiry"),
        ).where(InventoryAnalysisResult.firm_id == firm_id)
        if project_id:
            ar_q = ar_q.where(InventoryAnalysisResult.project_id == project_id)
        ar_row = (await db.execute(ar_q)).first()

        # 4) 供应商TOP10（按库存余额降序）
        from app.models.inventory_analysis import InventorySupplierSummary
        sup_q = select(InventorySupplierSummary).where(
            InventorySupplierSummary.firm_id == firm_id
        )
        if project_id:
            sup_q = sup_q.where(InventorySupplierSummary.project_id == project_id)
        if period:
            sup_q = sup_q.where(InventorySupplierSummary.period == period)
        sup_q = sup_q.order_by(InventorySupplierSummary.stock_balance.desc()).limit(10)
        sup_rows = (await db.execute(sup_q)).scalars().all()
        supplier_top10 = [
            {
                "name": s.supplier_name,
                "stock_balance": float(s.stock_balance or 0),
                "turnover_days": float(s.turnover_days or 0),
            }
            for s in sup_rows
        ]

        # 5) 采购员业绩
        from app.models.inventory_analysis import InventoryBuyerSummary
        buy_q = select(InventoryBuyerSummary).where(
            InventoryBuyerSummary.firm_id == firm_id
        )
        if project_id:
            buy_q = buy_q.where(InventoryBuyerSummary.project_id == project_id)
        if period:
            buy_q = buy_q.where(InventoryBuyerSummary.period == period)
        buy_rows = (await db.execute(buy_q)).scalars().all()
        buyer_performance = [
            {
                "name": b.buyer_name,
                "total_score": float(b.total_score or 0),
                "turnover_score": float(b.turnover_score or 0),
                "expiry_score": float(b.expiry_score or 0),
            }
            for b in buy_rows
        ]

        # 6) 品类分布
        cat_q = select(
            InventoryProduct.category,
            func.count(InventoryProduct.id).label("count"),
        ).where(InventoryProduct.firm_id == firm_id)
        if project_id:
            cat_q = cat_q.where(InventoryProduct.project_id == project_id)
        cat_q = cat_q.group_by(InventoryProduct.category)
        cat_rows = (await db.execute(cat_q)).all()
        category_distribution = [
            {"category": c.category or "未分类", "count": c.count}
            for c in cat_rows
        ]

        # 公司名
        company_name = "审计客户"
        if project_id:
            proj = (await db.execute(
                select(AuditProject).where(AuditProject.id == project_id)
            )).scalar_one_or_none()
            if proj and proj.client_id:
                client = (await db.execute(
                    select(Client).where(Client.id == proj.client_id)
                )).scalar_one_or_none()
                if client:
                    company_name = client.client_name

        return {
            "title": f"库存月度分析报告 - {default_period}",
            "period": default_period,
            "company_name": company_name,
            "total_stock_balance": f"{total_stock:,.2f}",
            "total_sales": f"{total_sales:,.2f}",
            "turnover_days": str(turnover_days),
            "expired_amount": f"{float(ar_row.expired or 0):,.2f}" if ar_row else "0.00",
            "near_expiry_amount": f"{float(ar_row.near_expiry or 0):,.2f}" if ar_row else "0.00",
            "category_distribution": category_distribution,
            "supplier_top10": supplier_top10,
            "buyer_performance": buyer_performance,
        }

    elif template_type == "audit_finding":
        # 审计发现 — 聚合项目和错报数据
        proj_q = select(AuditProject).where(AuditProject.firm_id == firm_id)
        if project_id:
            proj_q = proj_q.where(AuditProject.id == project_id)
        proj_rows = (await db.execute(proj_q)).scalars().all()

        # 凭证统计
        voucher_q = select(func.count(Voucher.id)).where(Voucher.firm_id == firm_id)
        if project_id:
            voucher_q = voucher_q.where(Voucher.project_id == project_id)
        voucher_count = (await db.execute(voucher_q)).scalar() or 0

        # 告警统计
        alert_q = select(func.count(AlertRecord.id)).where(AlertRecord.firm_id == firm_id)
        if project_id:
            alert_q = alert_q.where(AlertRecord.project_id == project_id)
        alert_count = (await db.execute(alert_q)).scalar() or 0

        # 底稿统计
        wp_q = select(func.count(Workpaper.id)).where(Workpaper.firm_id == firm_id)
        if project_id:
            wp_q = wp_q.where(Workpaper.project_id == project_id)
        wp_count = (await db.execute(wp_q)).scalar() or 0

        project_name = proj_rows[0].project_name if proj_rows else "未指定项目"
        client_name = "审计客户"
        if proj_rows and proj_rows[0].client_id:
            client = (await db.execute(
                select(Client).where(Client.id == proj_rows[0].client_id)
            )).scalar_one_or_none()
            if client:
                client_name = client.client_name

        findings_count = alert_count + wp_count
        risk_level = "高" if findings_count > 10 else ("中" if findings_count > 3 else "低")

        return {
            "title": f"审计发现报告 - {project_name}",
            "project_name": project_name,
            "client_name": client_name,
            "audit_period": default_period,
            "findings_count": str(findings_count),
            "risk_level": risk_level,
            "findings_list": f"凭证总数: {voucher_count}条, 告警: {alert_count}条, 底稿: {wp_count}篇",
            "recommendations": "（AI将根据数据自动生成建议）",
        }

    elif template_type == "risk_assessment":
        # 风险评估 — 聚合告警和风险数据
        alert_q = select(
            AlertRecord.severity,
            func.count(AlertRecord.id).label("count"),
        ).where(AlertRecord.firm_id == firm_id)
        if project_id:
            alert_q = alert_q.where(AlertRecord.project_id == project_id)
        alert_q = alert_q.group_by(AlertRecord.severity)
        alert_rows = (await db.execute(alert_q)).all()

        severity_map = {row.severity: row.count for row in alert_rows}
        high_count = severity_map.get("high", 0) + severity_map.get("critical", 0)
        total_alerts = sum(severity_map.values())
        risk_score = min(100, high_count * 15 + (total_alerts - high_count) * 5)
        risk_level = "高" if risk_score >= 60 else ("中" if risk_score >= 30 else "低")

        project_name = "全部项目"
        if project_id:
            proj = (await db.execute(
                select(AuditProject).where(AuditProject.id == project_id)
            )).scalar_one_or_none()
            if proj:
                project_name = proj.project_name

        risk_factors = []
        for sev, cnt in severity_map.items():
            label = {"critical": "严重", "high": "高", "medium": "中", "low": "低"}.get(sev, sev)
            risk_factors.append(f"{label}风险: {cnt}项")

        return {
            "title": f"风险评估报告 - {project_name}",
            "project_name": project_name,
            "risk_score": str(risk_score),
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "control_measures": "（AI将根据风险数据自动生成控制建议）",
        }

    elif template_type == "custom":
        # 自定义 — 返回基本统计
        proj_count = (await db.execute(
            select(func.count(AuditProject.id)).where(AuditProject.firm_id == firm_id)
        )).scalar() or 0
        voucher_count = (await db.execute(
            select(func.count(Voucher.id)).where(Voucher.firm_id == firm_id)
        )).scalar() or 0
        wp_count = (await db.execute(
            select(func.count(Workpaper.id)).where(Workpaper.firm_id == firm_id)
        )).scalar() or 0

        return {
            "title": f"自定义报告 - {now.strftime('%Y-%m-%d')}",
            "project_count": str(proj_count),
            "voucher_count": str(voucher_count),
            "workpaper_count": str(wp_count),
            "generated_date": now.strftime("%Y-%m-%d %H:%M:%S"),
        }

    else:
        return {"title": f"报告 - {now.strftime('%Y-%m-%d')}"}


@router.get("/generate/variables/{template_type}", summary="获取模板变量")
async def get_template_variables(
    template_type: str,
    current_user: dict = Depends(get_current_user),
):
    """获取指定模板类型的可用变量列表"""
    variables = BUILTIN_VARIABLES.get(template_type, {})
    if not variables and template_type != "custom":
        raise AuditException(message=f"不支持的模板类型: {template_type}", code=400)
    return success_response(data={
        "type": template_type,
        "variables": variables,
    })


# ==================== 生成的报告管理 ====================

@router.get("/reports", summary="报告列表")
async def list_reports(
    project_id: Optional[int] = Query(None, description="项目ID"),
    status: Optional[int] = Query(None, description="状态: 1-草稿 2-已发布 3-已归档"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取已生成报告列表（分页）"""
    firm_id = current_user.get("firm_id", 1)
    reports, total = await generated_report_service.get_list(
        db, firm_id=firm_id, project_id=project_id, status=status,
        page=page, page_size=page_size,
    )
    # 列表不返回 content_html（太大），只返回摘要字段
    data = []
    for r in reports:
        d = r.to_dict()
        d.pop("content_html", None)
        d.pop("content_json", None)
        data.append(d)
    return page_response(data=data, total=total, page=page, page_size=page_size)


@router.get("/reports/{report_id}", summary="报告详情")
async def get_report(
    report_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取报告详情（含完整HTML内容）"""
    report = await generated_report_service.get_by_id(db, report_id)
    if not report:
        raise AuditException(message="报告不存在", code=404)
    return success_response(data=report.to_dict())


@router.put("/reports/{report_id}/status", summary="更新报告状态")
async def update_report_status(
    report_id: int,
    status: int = Query(..., description="目标状态: 1-草稿 2-已发布 3-已归档"),
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """更新报告状态（发布/归档/恢复草稿）"""
    if status not in (1, 2, 3):
        raise AuditException(message="无效的状态值，可选: 1-草稿 2-已发布 3-已归档", code=400)
    report = await generated_report_service.update_status(db, report_id, status)
    if not report:
        raise AuditException(message="报告不存在", code=404)
    status_label = REPORT_STATUS_LABELS.get(status, "未知")
    return success_response(data=report.to_dict(), message=f"报告状态已更新为: {status_label}")


@router.delete("/reports/{report_id}", summary="删除报告")
async def delete_report(
    report_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """删除报告"""
    success = await generated_report_service.delete(db, report_id)
    if not success:
        raise AuditException(message="报告不存在", code=404)
    return success_response(message="报告删除成功")


@router.get("/reports/{report_id}/export", summary="导出报告")
async def export_report(
    report_id: int,
    format: str = Query("html", description="导出格式: html"),
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """导出报告（当前支持HTML格式直接返回）"""
    report = await generated_report_service.get_by_id(db, report_id)
    if not report:
        raise AuditException(message="报告不存在", code=404)

    if format == "html":
        return HTMLResponse(
            content=report.content_html or "<p>报告内容为空</p>",
            headers={
                "Content-Disposition": f'inline; filename="report_{report_id}.html"'
            },
        )
    else:
        # 返回HTML内容，前端可自行处理PDF转换
        return success_response(data={
            "report_id": report.id,
            "format": format,
            "content_html": report.content_html,
            "message": "请在前端使用html2pdf等工具将HTML转换为PDF",
        })


@router.post("/reports/{report_id}/regenerate", summary="重新生成报告")
async def regenerate_report(
    report_id: int,
    data_context: Optional[dict] = None,
    ai_model: Optional[str] = Query(None, description="AI模型"),
    db_ai: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """重新生成报告（使用最新数据或新数据上下文）"""
    report = await generated_report_service.get_by_id(db_ai, report_id)
    if not report:
        raise AuditException(message="报告不存在", code=404)

    user_id = current_user.get("id") or current_user.get("user_id")

    # 使用新数据或原有数据
    context = data_context or {}
    if not context and report.content_json:
        try:
            context = json.loads(report.content_json)
        except (json.JSONDecodeError, TypeError):
            context = {}

    updated_report = await report_generator.regenerate(
        db_ai=db_ai,
        report=report,
        data_context=context,
        ai_model=ai_model or report.ai_model or "gpt-4o",
        user_id=user_id,
    )

    return success_response(data=updated_report.to_dict(), message="报告重新生成成功")


# ==================== 统计 ====================

@router.get("/statistics", summary="报告统计")
async def get_report_statistics(
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取报告统计（按状态/模板类型分组）"""
    firm_id = current_user.get("firm_id", 1)
    from sqlalchemy import select, func

    # 按状态统计
    status_query = (
        select(GeneratedReport.status, func.count(GeneratedReport.id))
        .where(GeneratedReport.firm_id == firm_id)
        .group_by(GeneratedReport.status)
    )
    status_result = await db.execute(status_query)
    by_status = {row[0]: row[1] for row in status_result.all()}

    # 总数
    total = sum(by_status.values())

    return success_response(data={
        "total": total,
        "by_status": {
            "draft": by_status.get(1, 0),
            "published": by_status.get(2, 0),
            "archived": by_status.get(3, 0),
        },
    })
