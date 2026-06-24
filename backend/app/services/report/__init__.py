"""
智审慧计 - 报告生成服务层
包含：模板CRUD、报告生成引擎、报告CRUD
"""
import json
import re
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import ReportTemplate, GeneratedReport
from app.schemas.report import (
    ReportTemplateCreate,
    ReportTemplateUpdate,
    GeneratedReportCreate,
)
from app.services.ai_gateway import AIGatewayService
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# 报告状态映射
REPORT_STATUS_LABELS = {1: "草稿", 2: "已发布", 3: "已归档"}

# 模板类型映射
TEMPLATE_TYPE_LABELS = {
    "inventory_monthly": "库存月度分析报告",
    "audit_finding": "审计发现报告",
    "risk_assessment": "风险评估报告",
    "custom": "自定义报告",
}

# 内置模板变量说明
BUILTIN_VARIABLES = {
    "inventory_monthly": {
        "title": "报告标题",
        "period": "分析期间",
        "company_name": "公司名称",
        "total_stock_balance": "库存余额合计",
        "total_sales": "销售总额",
        "turnover_days": "平均周转天数",
        "expired_amount": "过期金额",
        "near_expiry_amount": "近效期金额",
        "category_distribution": "品类分布",
        "supplier_top10": "供应商TOP10",
        "buyer_performance": "采购员业绩",
        "ai_summary": "AI分析摘要",
        "generated_date": "生成日期",
    },
    "audit_finding": {
        "title": "报告标题",
        "project_name": "项目名称",
        "client_name": "客户名称",
        "audit_period": "审计期间",
        "findings_count": "发现数量",
        "risk_level": "风险等级",
        "findings_list": "发现列表",
        "recommendations": "审计建议",
        "ai_summary": "AI分析摘要",
        "generated_date": "生成日期",
    },
    "risk_assessment": {
        "title": "报告标题",
        "project_name": "项目名称",
        "risk_score": "风险评分",
        "risk_level": "风险等级",
        "risk_factors": "风险因素",
        "control_measures": "控制措施",
        "ai_summary": "AI分析摘要",
        "generated_date": "生成日期",
    },
}


class ReportTemplateService:
    """报告模板CRUD服务"""

    async def get_list(
        self,
        db: AsyncSession,
        firm_id: int,
        page: int = 1,
        page_size: int = 20,
        type: Optional[str] = None,
    ) -> Tuple[List[ReportTemplate], int]:
        """获取模板列表（分页）"""
        query = select(ReportTemplate).where(ReportTemplate.firm_id == firm_id)
        if type:
            query = query.where(ReportTemplate.type == type)
        query = query.order_by(desc(ReportTemplate.created_at))

        # 计算总数
        count_query = select(func.count()).select_from(
            query.subquery()
        )
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # 分页查询
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        templates = list(result.scalars().all())

        return templates, total

    async def get_by_id(self, db: AsyncSession, template_id: int) -> Optional[ReportTemplate]:
        """获取模板详情"""
        result = await db.execute(
            select(ReportTemplate).where(ReportTemplate.id == template_id)
        )
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, data: ReportTemplateCreate) -> ReportTemplate:
        """创建模板"""
        template = ReportTemplate(**data.model_dump())
        db.add(template)
        await db.flush()
        await db.refresh(template)
        return template

    async def update(self, db: AsyncSession, template_id: int, data: ReportTemplateUpdate) -> Optional[ReportTemplate]:
        """更新模板"""
        template = await self.get_by_id(db, template_id)
        if not template:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(template, key, value)
        await db.flush()
        await db.refresh(template)
        return template

    async def delete(self, db: AsyncSession, template_id: int) -> bool:
        """删除模板"""
        template = await self.get_by_id(db, template_id)
        if not template:
            return False
        if template.is_builtin == 1:
            return False  # 内置模板不允许删除
        await db.delete(template)
        await db.flush()
        return True


class ReportGenerator:
    """报告生成引擎"""

    def __init__(self):
        self.ai_gateway = AIGatewayService()

    async def generate(
        self,
        db_ai: AsyncSession,
        template: ReportTemplate,
        data_context: Dict[str, Any],
        firm_id: int,
        user_id: int,
        project_id: Optional[int] = None,
        title: Optional[str] = None,
        ai_model: str = "gpt-4o",
        output_format: str = "html",
    ) -> GeneratedReport:
        """
        报告生成流程:
        1. 调用 AI Gateway 生成摘要/结论
        2. 将 data_context + AI摘要 填充到模板
        3. 渲染为HTML
        4. 存入 generated_report 表
        """
        # 1. 调用AI生成摘要
        ai_summary = await self._generate_ai_summary(
            template=template,
            data_context=data_context,
            ai_model=ai_model,
            user_id=str(user_id),
        )

        # 2. 渲染HTML
        rendered_html = self.render_html(
            template_html=template.content_template,
            data=data_context,
            ai_summary=ai_summary,
        )

        # 3. 构建报告标题
        if not title:
            title = f"{template.name} - {datetime.now().strftime('%Y%m%d')}"

        # 4. 持久化到数据库
        report = GeneratedReport(
            firm_id=firm_id,
            template_id=template.id,
            project_id=project_id,
            title=title,
            content_html=rendered_html,
            content_json=json.dumps(data_context, ensure_ascii=False, default=str),
            format=output_format,
            status=1,  # 草稿
            generated_by=user_id,
            ai_model=ai_model,
            ai_summary=ai_summary,
        )
        db_ai.add(report)
        await db_ai.flush()
        await db_ai.refresh(report)

        logger.info(f"报告生成成功: id={report.id}, template={template.name}, model={ai_model}")
        return report

    async def _generate_ai_summary(
        self,
        template: ReportTemplate,
        data_context: Dict[str, Any],
        ai_model: str,
        user_id: str,
    ) -> str:
        """调用AI生成报告摘要"""
        # 构建分析上下文
        data_str = json.dumps(data_context, ensure_ascii=False, default=str)
        if len(data_str) > 15000:
            data_str = data_str[:15000] + "\n... (数据截断)"

        prompt = f"""你是一个专业的审计报告撰写专家。请根据以下模板类型和数据，生成一份专业的审计报告摘要。

模板类型: {TEMPLATE_TYPE_LABELS.get(template.type, template.type)}
模板名称: {template.name}
模板描述: {template.description or '无'}

报告数据:
{data_str}

要求:
1. 摘要应包含关键发现、风险提示和建议
2. 使用专业但易懂的语言
3. 结构清晰，分段落阐述
4. 控制在500字以内
5. 使用中文"""

        try:
            result = await self.ai_gateway.analyze(
                feature_type="report_generation",
                context=prompt,
                model=ai_model,
                user_id=user_id,
            )
            # 从AI响应中提取内容
            if isinstance(result, dict):
                choices = result.get("choices", [])
                if choices:
                    return choices[0].get("message", {}).get("content", "")
            return str(result)
        except Exception as e:
            logger.warning(f"AI摘要生成失败，使用默认摘要: {e}")
            return f"报告摘要生成失败（AI服务不可用）。请手动补充摘要内容。错误信息: {str(e)}"

    def render_html(
        self,
        template_html: str,
        data: Dict[str, Any],
        ai_summary: str,
    ) -> str:
        """
        渲染HTML: 将 {{变量}} 占位符替换为实际数据
        同时注入AI摘要和生成时间
        """
        # 合并数据
        render_data = {**data}
        render_data["ai_summary"] = ai_summary
        render_data["generated_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 替换 {{variable}} 占位符
        def replace_placeholder(match):
            var_name = match.group(1).strip()
            value = render_data.get(var_name, "")
            if isinstance(value, (list, dict)):
                return json.dumps(value, ensure_ascii=False, default=str)
            return str(value) if value is not None else ""

        rendered = re.sub(r'\{\{(\w+)\}\}', replace_placeholder, template_html)
        return rendered

    async def regenerate(
        self,
        db_ai: AsyncSession,
        report: GeneratedReport,
        data_context: Dict[str, Any],
        ai_model: str = "gpt-4o",
        user_id: int = 0,
    ) -> GeneratedReport:
        """重新生成报告（使用最新数据）"""
        # 获取原始模板
        from app.db.session import AsyncSessionCore
        # 注意：这里需要从core库读模板，但当前只有ai库会话
        # 模板信息通过 report.template_id 关联，重新生成时需外部传入模板
        # 此处简化处理：直接用新数据重新渲染
        ai_summary = await self._generate_ai_summary_simple(
            data_context=data_context,
            ai_model=ai_model,
            user_id=str(user_id),
        )

        report.content_json = json.dumps(data_context, ensure_ascii=False, default=str)
        report.ai_summary = ai_summary
        report.ai_model = ai_model
        report.status = 1  # 重置为草稿
        report.updated_at = datetime.now()

        await db_ai.flush()
        await db_ai.refresh(report)
        return report

    async def _generate_ai_summary_simple(
        self,
        data_context: Dict[str, Any],
        ai_model: str,
        user_id: str,
    ) -> str:
        """简化版AI摘要生成（重新生成时使用）"""
        data_str = json.dumps(data_context, ensure_ascii=False, default=str)
        if len(data_str) > 15000:
            data_str = data_str[:15000] + "\n... (数据截断)"

        prompt = f"""请根据以下审计数据生成一份简要的分析摘要，包含关键发现和建议:

{data_str}

要求: 500字以内，中文，结构清晰。"""

        try:
            result = await self.ai_gateway.analyze(
                feature_type="report_generation",
                context=prompt,
                model=ai_model,
                user_id=user_id,
            )
            if isinstance(result, dict):
                choices = result.get("choices", [])
                if choices:
                    return choices[0].get("message", {}).get("content", "")
            return str(result)
        except Exception as e:
            logger.warning(f"AI摘要重新生成失败: {e}")
            return f"摘要重新生成失败: {str(e)}"


class GeneratedReportService:
    """生成报告CRUD服务"""

    async def get_list(
        self,
        db: AsyncSession,
        firm_id: int,
        project_id: Optional[int] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[GeneratedReport], int]:
        """获取报告列表（分页）"""
        query = select(GeneratedReport).where(GeneratedReport.firm_id == firm_id)
        if project_id is not None:
            query = query.where(GeneratedReport.project_id == project_id)
        if status is not None:
            query = query.where(GeneratedReport.status == status)
        query = query.order_by(desc(GeneratedReport.created_at))

        # 计算总数
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # 分页查询
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        reports = list(result.scalars().all())

        return reports, total

    async def get_by_id(self, db: AsyncSession, report_id: int) -> Optional[GeneratedReport]:
        """获取报告详情"""
        result = await db.execute(
            select(GeneratedReport).where(GeneratedReport.id == report_id)
        )
        return result.scalar_one_or_none()

    async def update_status(self, db: AsyncSession, report_id: int, status: int) -> Optional[GeneratedReport]:
        """更新报告状态（发布/归档）"""
        report = await self.get_by_id(db, report_id)
        if not report:
            return None
        report.status = status
        await db.flush()
        await db.refresh(report)
        return report

    async def delete(self, db: AsyncSession, report_id: int) -> bool:
        """删除报告"""
        report = await self.get_by_id(db, report_id)
        if not report:
            return False
        await db.delete(report)
        await db.flush()
        return True


# 全局单例
report_template_service = ReportTemplateService()
report_generator = ReportGenerator()
generated_report_service = GeneratedReportService()
