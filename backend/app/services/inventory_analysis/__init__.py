"""
智审慧计 - 库存分析 Service层

计算逻辑说明:
1. 库存余额差异 = 期末库存_业务口径 - 期末库存_财务口径
2. 效期分段 (按距过期月数):
   - 已过期 → 跌价比例 100%
   - 0-6个月 → 跌价比例 50%
   - 7-9个月 → 跌价比例 0%
   - 9个月以上 → 跌价比例 0%
3. 跌价计提 = 各批次金额 × 对应跌价比例
4. 净跌价 = 跌价计提合计 - 供应商可扣合计
5. 周转类型 (优先级): 首次采购 → 不动销 → 慢周转(>90天) → 正常
6. 周转天数 = 期末库存_财务口径 / (近3月平均销售成本/90)
7. TOP标记: 近效期TOP(按净跌价降序) / 慢周转TOP(按周转天数降序)
"""
import heapq
import json
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory_analysis import (
    InventoryProduct,
    InventoryLedger,
    InventoryExpiry,
    InventoryAnalysisResult,
    InventorySummary,
    InventorySupplierSummary,
    InventoryBuyerSummary,
    InventoryPeriodComparison,
)


class InventoryProductService:
    """商品基础信息服务"""

    async def get_list(
        self,
        db: AsyncSession,
        project_id: int,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
    ) -> Tuple[List[InventoryProduct], int]:
        """获取商品列表"""
        stmt = select(InventoryProduct).where(
            InventoryProduct.project_id == project_id,
            InventoryProduct.status == 1,
        )

        if keyword:
            stmt = stmt.where(
                (InventoryProduct.product_code.contains(keyword))
                | (InventoryProduct.product_name.contains(keyword))
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar() or 0

        stmt = (
            stmt.order_by(InventoryProduct.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_code(
        self, db: AsyncSession, project_id: int, product_code: str
    ) -> Optional[InventoryProduct]:
        """按编码查询商品"""
        stmt = select(InventoryProduct).where(
            InventoryProduct.project_id == project_id,
            InventoryProduct.product_code == product_code,
            InventoryProduct.status == 1,
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def batch_create(
        self, db: AsyncSession, project_id: int, items: List[Dict[str, Any]]
    ) -> Tuple[int, int, List[str]]:
        """批量创建商品，返回 (成功数, 失败数, 错误列表)"""
        success_count = 0
        error_count = 0
        errors = []

        for item in items:
            try:
                product_code = item.get("product_code")
                if not product_code:
                    raise ValueError("商品编码不能为空")

                # 检查是否已存在
                existing = await self.get_by_code(db, project_id, product_code)
                if existing:
                    # 更新已有记录
                    existing.product_name = item.get("product_name", existing.product_name)
                    existing.category = item.get("category", existing.category)
                    existing.brand = item.get("brand", existing.brand)
                    existing.specification = item.get("specification", existing.specification)
                    existing.unit = item.get("unit", existing.unit)
                    success_count += 1
                    continue

                product = InventoryProduct(
                    project_id=project_id,
                    product_code=product_code,
                    product_name=item.get("product_name", ""),
                    category=item.get("category"),
                    brand=item.get("brand"),
                    specification=item.get("specification"),
                    unit=item.get("unit"),
                )
                db.add(product)
                success_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f"商品编码 {item.get('product_code', '?')}: {str(e)}")

        if success_count > 0:
            await db.flush()

        return success_count, error_count, errors


class InventoryLedgerService:
    """进销存台账服务"""

    async def get_list(
        self,
        db: AsyncSession,
        project_id: int,
        period: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[InventoryLedger], int]:
        """获取进销存数据列表"""
        stmt = select(InventoryLedger).where(
            InventoryLedger.project_id == project_id,
            InventoryLedger.status == 1,
        )

        if period:
            stmt = stmt.where(InventoryLedger.period == period)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar() or 0

        stmt = (
            stmt.order_by(InventoryLedger.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def batch_create(
        self, db: AsyncSession, project_id: int, items: List[Dict[str, Any]]
    ) -> Tuple[int, int, List[str]]:
        """批量创建进销存数据"""
        success_count = 0
        error_count = 0
        errors = []

        for item in items:
            try:
                product_id = item.get("product_id")
                period = item.get("period")
                if not product_id or not period:
                    raise ValueError("product_id 和 period 不能为空")

                ledger = InventoryLedger(
                    project_id=project_id,
                    product_id=product_id,
                    period=period,
                    opening_stock_financial=item.get("opening_stock_financial", 0) or 0,
                    opening_stock_business=item.get("opening_stock_business", 0) or 0,
                    purchases_current=item.get("purchases_current", 0) or 0,
                    purchases_prev1=item.get("purchases_prev1", 0) or 0,
                    purchases_prev2=item.get("purchases_prev2", 0) or 0,
                    sales_current=item.get("sales_current", 0) or 0,
                    sales_prev1=item.get("sales_prev1", 0) or 0,
                    sales_prev2=item.get("sales_prev2", 0) or 0,
                    sales_cost_current=item.get("sales_cost_current", 0) or 0,
                    sales_cost_prev1=item.get("sales_cost_prev1", 0) or 0,
                    sales_cost_prev2=item.get("sales_cost_prev2", 0) or 0,
                    closing_stock_financial=item.get("closing_stock_financial", 0) or 0,
                    closing_stock_business=item.get("closing_stock_business", 0) or 0,
                    supplier_name=item.get("supplier_name"),
                    buyer_name=item.get("buyer_name"),
                )
                db.add(ledger)
                success_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f"商品ID {item.get('product_id', '?')}: {str(e)}")

        if success_count > 0:
            await db.flush()

        return success_count, error_count, errors


class InventoryExpiryService:
    """效期明细服务"""

    async def get_list(
        self,
        db: AsyncSession,
        project_id: int,
        period: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[InventoryExpiry], int]:
        """获取效期数据列表"""
        stmt = select(InventoryExpiry).where(
            InventoryExpiry.project_id == project_id,
            InventoryExpiry.status == 1,
        )

        if period:
            stmt = stmt.where(InventoryExpiry.period == period)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar() or 0

        stmt = (
            stmt.order_by(InventoryExpiry.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def batch_create(
        self, db: AsyncSession, project_id: int, items: List[Dict[str, Any]]
    ) -> Tuple[int, int, List[str]]:
        """批量创建效期数据"""
        success_count = 0
        error_count = 0
        errors = []

        for item in items:
            try:
                product_id = item.get("product_id")
                period = item.get("period")
                if not product_id or not period:
                    raise ValueError("product_id 和 period 不能为空")

                expiry = InventoryExpiry(
                    project_id=project_id,
                    product_id=product_id,
                    period=period,
                    batch_no=item.get("batch_no"),
                    expiry_date=item.get("expiry_date"),
                    quantity=item.get("quantity", 0) or 0,
                    amount=item.get("amount", 0) or 0,
                    supplier_name=item.get("supplier_name"),
                    supplier_returnable=bool(item.get("supplier_returnable", False)),
                )
                db.add(expiry)
                success_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f"商品ID {item.get('product_id', '?')}: {str(e)}")

        if success_count > 0:
            await db.flush()

        return success_count, error_count, errors


class InventoryAnalysisService:
    """库存分析计算服务

    核心计算流程:
    1. 拉取该期间所有商品、台账、效期数据
    2. 按商品聚合计算: 库存差异、效期分段、跌价计提、周转天数
    3. 标记TOP产品
    4. 生成汇总统计并持久化
    """

    # ---------- 效期分段 & 跌价比例 ----------
    EXPIRY_THRESHOLDS = [
        ("已过期", 1.0),      # 距过期 ≤ 0 月
        ("0-6个月", 0.5),     # 0 < 距过期 ≤ 6 月
        ("7-9个月", 0.0),     # 6 < 距过期 ≤ 9 月
        ("9个月以上", 0.0),   # 距过期 > 9 月
    ]

    async def calculate(
        self,
        db: AsyncSession,
        project_id: int,
        period: str,
        top_n: int = 10,
    ) -> Dict[str, Any]:
        """执行库存分析计算

        Args:
            db: 异步数据库会话
            project_id: 审计项目ID
            period: 分析期间 (YYYY-MM)
            top_n: TOP产品数量

        Returns:
            包含计算结果条数等信息的字典
        """

        # ---- 1. 拉取源数据 ----
        # 商品
        products_stmt = select(InventoryProduct).where(
            InventoryProduct.project_id == project_id,
            InventoryProduct.status == 1,
        )
        products = (await db.execute(products_stmt)).scalars().all()
        product_map = {p.id: p for p in products}

        # 台账
        ledger_stmt = select(InventoryLedger).where(
            InventoryLedger.project_id == project_id,
            InventoryLedger.period == period,
            InventoryLedger.status == 1,
        )
        ledgers = (await db.execute(ledger_stmt)).scalars().all()
        ledger_map = {l.product_id: l for l in ledgers}

        # 效期
        expiry_stmt = select(InventoryExpiry).where(
            InventoryExpiry.project_id == project_id,
            InventoryExpiry.period == period,
            InventoryExpiry.status == 1,
        )
        expiries = (await db.execute(expiry_stmt)).scalars().all()
        # 按 product_id 分组
        expiry_map: Dict[int, List[InventoryExpiry]] = {}
        for e in expiries:
            expiry_map.setdefault(e.product_id, []).append(e)

        # ---- 2. 删除该期间旧分析结果 ----
        del_stmt = delete(InventoryAnalysisResult).where(
            InventoryAnalysisResult.project_id == project_id,
            InventoryAnalysisResult.period == period,
        )
        await db.execute(del_stmt)

        del_summary = delete(InventorySummary).where(
            InventorySummary.project_id == project_id,
            InventorySummary.period == period,
        )
        await db.execute(del_summary)

        # ---- 3. 逐商品计算 ----
        results: List[InventoryAnalysisResult] = []
        period_year, period_month = self._parse_period(period)
        period_date = datetime(period_year, period_month, 1)

        for product in products:
            ledger = ledger_map.get(product.id)
            batch_list = expiry_map.get(product.id, [])

            # 库存余额
            opening_stock = ledger.opening_stock_financial if ledger else 0
            closing_financial = ledger.closing_stock_financial if ledger else 0
            closing_business = ledger.closing_stock_business if ledger else 0
            stock_diff = round(closing_business - closing_financial, 2) if ledger else 0

            # 差异标记
            if abs(stock_diff) < 0.01:
                stock_diff_flag = "一致"
            elif stock_diff > 0:
                stock_diff_flag = "业务>财务"
            else:
                stock_diff_flag = "业务<财务"

            # 采购额 & 销售成本
            purchases_current = ledger.purchases_current if ledger else 0
            purchases_prev1 = ledger.purchases_prev1 if ledger else 0
            purchases_prev2 = ledger.purchases_prev2 if ledger else 0
            sales_cost_current = ledger.sales_cost_current if ledger else 0
            sales_cost_prev1 = ledger.sales_cost_prev1 if ledger else 0
            sales_cost_prev2 = ledger.sales_cost_prev2 if ledger else 0

            # ---- 效期分析 (按批次计算) ----
            total_depreciation = 0.0
            total_supplier_deductible = 0.0
            min_months_to_expiry = None
            best_segment = "9个月以上"

            for batch in batch_list:
                batch_amount = batch.amount or 0
                months_to_exp = self._calc_months_to_expiry(batch.expiry_date, period_date)

                # 确定效期分段和跌价比例
                segment, rate = self._classify_expiry(months_to_exp)

                batch_depreciation = round(batch_amount * rate, 2)
                total_depreciation += batch_depreciation

                # 供应商可退换货 → 可扣
                if batch.supplier_returnable and batch_depreciation > 0:
                    total_supplier_deductible += batch_depreciation

                # 记录最小距过期月数（用于商品级展示）
                if min_months_to_expiry is None or (months_to_exp is not None and months_to_exp < min_months_to_expiry):
                    min_months_to_expiry = months_to_exp
                    best_segment = segment

            net_depreciation = round(total_depreciation - total_supplier_deductible, 2)

            # ---- 周转分析 ----
            avg_sales_cost = (sales_cost_current + sales_cost_prev1 + sales_cost_prev2) / 3.0
            turnover_type = self._classify_turnover(
                purchases_current, purchases_prev1, purchases_prev2,
                sales_cost_current, avg_sales_cost, closing_financial,
            )
            turnover_days = None
            if avg_sales_cost > 0 and closing_financial > 0:
                turnover_days = round(closing_financial / (avg_sales_cost / 90.0), 1)

            # 销售额
            sales_current = ledger.sales_current if ledger else 0
            sales_prev1 = ledger.sales_prev1 if ledger else 0
            sales_prev2 = ledger.sales_prev2 if ledger else 0

            result = InventoryAnalysisResult(
                project_id=project_id,
                product_id=product.id,
                period=period,
                product_code=product.product_code,
                product_name=product.product_name,
                category=product.category,
                opening_stock=opening_stock,
                closing_stock_financial=closing_financial,
                closing_stock_business=closing_business,
                stock_diff=stock_diff,
                stock_diff_flag=stock_diff_flag,
                expiry_segment=best_segment,
                months_to_expiry=min_months_to_expiry,
                depreciation_amount=round(total_depreciation, 2),
                depreciation_rate=0,  # 汇总后回填
                supplier_deductible=round(total_supplier_deductible, 2),
                net_depreciation=net_depreciation,
                turnover_type=turnover_type,
                turnover_days=turnover_days,
                purchases_current=purchases_current,
                purchases_prev1=purchases_prev1,
                purchases_prev2=purchases_prev2,
                sales_cost_current=sales_cost_current,
                sales_cost_prev1=sales_cost_prev1,
                sales_cost_prev2=sales_cost_prev2,
                sales_current=sales_current,
                sales_prev1=sales_prev1,
                sales_prev2=sales_prev2,
            )
            db.add(result)
            results.append(result)

        await db.flush()

        # ---- 4. 计算库存占比、排名 ----
        total_financial = sum(r.closing_stock_financial or 0 for r in results)
        # 按期末库存_财务口径降序排序
        results.sort(key=lambda r: r.closing_stock_financial or 0, reverse=True)

        for rank, r in enumerate(results, start=1):
            r.stock_rank = rank
            if total_financial > 0:
                r.stock_share = round((r.closing_stock_financial or 0) / total_financial * 100, 2)
            else:
                r.stock_share = 0

        await db.flush()

        # ---- 5. 标记 TOP ----
        # 近效期 TOP: 按净跌价降序取 top_n
        near_expiry_sorted = sorted(results, key=lambda r: r.net_depreciation or 0, reverse=True)
        near_expiry_ids = set()
        for r in near_expiry_sorted[:top_n]:
            if (r.net_depreciation or 0) > 0:
                r.is_near_expiry_top = True
                near_expiry_ids.add(r.id)

        # 慢周转 TOP: 按周转天数降序取 top_n
        slow_moving_sorted = sorted(
            [r for r in results if r.turnover_days is not None],
            key=lambda r: r.turnover_days or 0,
            reverse=True,
        )
        slow_moving_ids = set()
        for r in slow_moving_sorted[:top_n]:
            if (r.turnover_days or 0) > 90:
                r.is_slow_moving_top = True
                slow_moving_ids.add(r.id)

        await db.flush()

        # ---- 6. 生成汇总统计 ----
        summary = self._build_summary(project_id, period, results)
        db.add(summary)
        await db.flush()

        return {
            "product_count": len(results),
            "near_expiry_top_count": len(near_expiry_ids),
            "slow_moving_top_count": len(slow_moving_ids),
        }

    async def get_summary(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """获取汇总统计数据"""
        stmt = select(InventorySummary).where(
            InventorySummary.project_id == project_id,
            InventorySummary.period == period,
            InventorySummary.status == 1,
        )
        result = await db.execute(stmt)
        summary = result.scalar_one_or_none()

        if not summary:
            return {
                "total_products": 0,
                "total_closing_stock_financial": 0,
                "total_closing_stock_business": 0,
                "total_stock_diff": 0,
                "total_net_depreciation": 0,
                "avg_turnover_days": None,
                "no_sales_count": 0,
                "near_expiry_count": 0,
                "category_distribution": [],
                "turnover_distribution": [],
                "expiry_distribution": [],
            }

        return {
            "total_products": summary.total_products,
            "total_closing_stock_financial": summary.total_closing_stock_financial,
            "total_closing_stock_business": summary.total_closing_stock_business,
            "total_stock_diff": summary.total_stock_diff,
            "total_net_depreciation": summary.total_net_depreciation,
            "avg_turnover_days": summary.avg_turnover_days,
            "no_sales_count": summary.no_sales_count,
            "near_expiry_count": summary.near_expiry_count,
            "category_distribution": json.loads(summary.category_distribution or "[]"),
            "turnover_distribution": json.loads(summary.turnover_distribution or "[]"),
            "expiry_distribution": json.loads(summary.expiry_distribution or "[]"),
        }

    async def get_detail_list(
        self,
        db: AsyncSession,
        project_id: int,
        period: str,
        page: int = 1,
        page_size: int = 20,
        turnover_type: Optional[str] = None,
        expiry_segment: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> Tuple[List[InventoryAnalysisResult], int]:
        """获取明细计算结果列表"""
        stmt = select(InventoryAnalysisResult).where(
            InventoryAnalysisResult.project_id == project_id,
            InventoryAnalysisResult.period == period,
            InventoryAnalysisResult.status == 1,
        )

        if turnover_type:
            stmt = stmt.where(InventoryAnalysisResult.turnover_type == turnover_type)
        if expiry_segment:
            stmt = stmt.where(InventoryAnalysisResult.expiry_segment == expiry_segment)
        if keyword:
            stmt = stmt.where(
                (InventoryAnalysisResult.product_code.contains(keyword))
                | (InventoryAnalysisResult.product_name.contains(keyword))
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar() or 0

        stmt = (
            stmt.order_by(InventoryAnalysisResult.stock_rank.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await db.execute(stmt)
        return result.scalars().all(), total

    # ==================== 私有方法 ====================

    @staticmethod
    def _parse_period(period: str) -> Tuple[int, int]:
        """解析期间字符串，返回 (year, month)

        Raises:
            ValueError: 期间格式不合法（非 YYYY-MM 或月份越界）
        """
        parts = period.split("-")
        if len(parts) != 2:
            raise ValueError(f"期间格式应为 YYYY-MM，实际为: {period}")
        try:
            year, month = int(parts[0]), int(parts[1])
        except ValueError:
            raise ValueError(f"期间包含非数字字符: {period}")
        if not (1 <= month <= 12):
            raise ValueError(f"月份应为 01-12，实际为: {month}")
        return year, month

    @staticmethod
    def _calc_months_to_expiry(
        expiry_date_str: Optional[str], period_date: datetime
    ) -> Optional[float]:
        """计算距过期月数

        Args:
            expiry_date_str: 失效日期字符串 (支持 YYYY-MM-DD / YYYY/MM/DD / YYYYMMDD)
            period_date: 分析期间的第一天

        Returns:
            距过期月数 (正数=未过期, 负数=已过期), None 表示无法计算
        """
        if not expiry_date_str:
            return None

        exp_str = str(expiry_date_str).strip()
        exp_date = None

        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y-%m", "%Y/%m"):
            try:
                exp_date = datetime.strptime(exp_str, fmt)
                break
            except ValueError:
                continue

        if exp_date is None:
            return None

        # 以月为单位计算差异
        months = (exp_date.year - period_date.year) * 12 + (exp_date.month - period_date.month)
        # 补充天数精度
        day_diff = (exp_date.day - period_date.day) / 30.0
        return round(months + day_diff, 1)

    @classmethod
    def _classify_expiry(cls, months_to_expiry: Optional[float]) -> Tuple[str, float]:
        """确定效期分段和跌价比例

        Returns:
            (效期分段名称, 跌价比例)
        """
        if months_to_expiry is None:
            return "未知", 0.0

        if months_to_expiry <= 0:
            return "已过期", 1.0
        elif months_to_expiry <= 6:
            return "0-6个月", 0.5
        elif months_to_expiry <= 9:
            return "7-9个月", 0.0
        else:
            return "9个月以上", 0.0

    @staticmethod
    def _classify_turnover(
        purchases_current: float,
        purchases_prev1: float,
        purchases_prev2: float,
        sales_cost_current: float,
        avg_sales_cost: float,
        closing_stock_financial: float,
    ) -> str:
        """确定周转类型 (优先级: 首次采购 → 不动销 → 慢周转 → 正常)

        逻辑:
        - 首次采购: 当月有采购且前两月无采购
        - 不动销: 当月销售成本=0 且 库存>0
        - 慢周转: 周转天数 > 90天
        - 正常: 其余
        """
        has_current_purchase = (purchases_current or 0) > 0
        has_prev_purchase = (purchases_prev1 or 0) > 0 or (purchases_prev2 or 0) > 0

        # 首次采购
        if has_current_purchase and not has_prev_purchase:
            return "首次采购"

        # 不动销
        if (sales_cost_current or 0) == 0 and (closing_stock_financial or 0) > 0:
            return "不动销"

        # 慢周转
        if avg_sales_cost > 0 and closing_stock_financial > 0:
            days = closing_stock_financial / (avg_sales_cost / 90.0)
            if days > 90:
                return "慢周转"

        return "正常"

    def _build_summary(
        self,
        project_id: int,
        period: str,
        results: List[InventoryAnalysisResult],
    ) -> InventorySummary:
        """构建汇总统计记录"""

        total_products = len(results)
        total_closing_financial = sum(r.closing_stock_financial or 0 for r in results)
        total_closing_business = sum(r.closing_stock_business or 0 for r in results)
        total_stock_diff = sum(r.stock_diff or 0 for r in results)
        total_net_depreciation = sum(r.net_depreciation or 0 for r in results)

        # 平均周转天数（仅统计有周转天数的商品）
        days_list = [r.turnover_days for r in results if r.turnover_days is not None and r.turnover_days > 0]
        avg_turnover_days = round(sum(days_list) / len(days_list), 1) if days_list else None

        # 不动销品数
        no_sales_count = sum(1 for r in results if r.turnover_type == "不动销")

        # 近效期品数（已过期 或 0-6个月）
        near_expiry_count = sum(
            1 for r in results if r.expiry_segment in ("已过期", "0-6个月")
        )

        # 品类分布
        cat_map: Dict[str, Dict[str, Any]] = {}
        for r in results:
            cat = r.category or "未分类"
            if cat not in cat_map:
                cat_map[cat] = {"category": cat, "total_closing_stock": 0, "product_count": 0}
            cat_map[cat]["total_closing_stock"] += r.closing_stock_financial or 0
            cat_map[cat]["product_count"] += 1
        category_list = sorted(cat_map.values(), key=lambda x: x["total_closing_stock"], reverse=True)

        # 周转类型分布
        turnover_map: Dict[str, Dict[str, Any]] = {}
        for r in results:
            tt = r.turnover_type or "未知"
            if tt not in turnover_map:
                turnover_map[tt] = {"turnover_type": tt, "product_count": 0, "total_stock": 0}
            turnover_map[tt]["product_count"] += 1
            turnover_map[tt]["total_stock"] += r.closing_stock_financial or 0
        turnover_list = list(turnover_map.values())

        # 效期分布
        expiry_map: Dict[str, Dict[str, Any]] = {}
        for r in results:
            seg = r.expiry_segment or "未知"
            if seg not in expiry_map:
                expiry_map[seg] = {"expiry_segment": seg, "total_net_depreciation": 0, "product_count": 0}
            expiry_map[seg]["total_net_depreciation"] += r.net_depreciation or 0
            expiry_map[seg]["product_count"] += 1
        expiry_list = list(expiry_map.values())

        return InventorySummary(
            project_id=project_id,
            period=period,
            total_products=total_products,
            total_closing_stock_financial=round(total_closing_financial, 2),
            total_closing_stock_business=round(total_closing_business, 2),
            total_stock_diff=round(total_stock_diff, 2),
            total_net_depreciation=round(total_net_depreciation, 2),
            avg_turnover_days=avg_turnover_days,
            no_sales_count=no_sales_count,
            near_expiry_count=near_expiry_count,
            category_distribution=json.dumps(category_list, ensure_ascii=False),
            turnover_distribution=json.dumps(turnover_list, ensure_ascii=False),
            expiry_distribution=json.dumps(expiry_list, ensure_ascii=False),
        )


class V2InventoryAnalysisService:
    """V2多维度库存分析服务

    在V1基础上增加：多期对比、供应商分析、采购员评分、核心SKU分析
    """

    # ==================== V2增强计算 ====================

    async def calculate_v2(
        self,
        db: AsyncSession,
        project_id: int,
        period: str,
        periods_range: int = 6,
        top_n: int = 10,
    ) -> Dict[str, Any]:
        """V2增强计算：含同环比、库销比、供应商/采购员/SKU聚合

        Args:
            db: 异步数据库会话
            project_id: 审计项目ID
            period: 分析期间 (YYYY-MM)
            periods_range: 历史期间范围(月数)
            top_n: TOP产品数量

        Returns:
            计算结果摘要
        """
        # 1. 计算历史期间列表
        period_list = self._build_period_list(period, periods_range)

        # 2. 拉取所有期间的台账数据
        ledger_stmt = select(InventoryLedger).where(
            InventoryLedger.project_id == project_id,
            InventoryLedger.period.in_(period_list),
            InventoryLedger.status == 1,
        )
        ledgers = (await db.execute(ledger_stmt)).scalars().all()

        # 按 (product_id, period) 建索引
        ledger_index: Dict[tuple, InventoryLedger] = {}
        for l in ledgers:
            ledger_index[(l.product_id, l.period)] = l

        # 3. 拉取商品
        products_stmt = select(InventoryProduct).where(
            InventoryProduct.project_id == project_id,
            InventoryProduct.status == 1,
        )
        products = (await db.execute(products_stmt)).scalars().all()
        product_map = {p.id: p for p in products}

        # 3.5 预拉取所有期间的效期数据（避免 _process_single_period_v2 中 N+1 查询）
        expiry_stmt = select(InventoryExpiry).where(
            InventoryExpiry.project_id == project_id,
            InventoryExpiry.period.in_(period_list),
            InventoryExpiry.status == 1,
        )
        all_expiries = (await db.execute(expiry_stmt)).scalars().all()
        # 按 (product_id, period) 建索引
        expiry_index: Dict[tuple, List[InventoryExpiry]] = {}
        for e in all_expiries:
            expiry_index.setdefault((e.product_id, e.period), []).append(e)

        # 4. 对所有有台账数据的期间运行V1汇总（保证趋势图和同比数据完整）
        v1_service = InventoryAnalysisService()
        v1_result = None
        ledger_periods = set((l.period for l in ledgers))
        for p in period_list:
            if p in ledger_periods:
                p_result = await v1_service.calculate(db, project_id, p, top_n)
                if p == period:
                    v1_result = p_result
        if v1_result is None:
            v1_result = await v1_service.calculate(db, project_id, period, top_n)

        # 5. 对所有有台账数据的期间生成V2数据（供应商/采购员/期间对比）
        total_comp = 0
        total_supplier = 0
        total_buyer = 0
        for p in period_list:
            if p not in ledger_periods:
                continue
            comp_count, sup_count, buy_count = await self._process_single_period_v2(
                db, project_id, p, products, product_map, ledger_index, v1_service,
                expiry_index=expiry_index,
            )
            total_comp += comp_count
            total_supplier += sup_count
            total_buyer += buy_count

        await db.flush()

        return {
            "v1_result": v1_result,
            "periods_processed": len(ledger_periods),
            "period_comparison_count": total_comp,
            "supplier_summary_count": total_supplier,
            "buyer_summary_count": total_buyer,
        }

    async def _process_single_period_v2(
        self,
        db: AsyncSession,
        project_id: int,
        period: str,
        products,
        product_map,
        ledger_index: Dict[tuple, InventoryLedger],
        v1_service: InventoryAnalysisService,
        expiry_index: Optional[Dict[tuple, List[InventoryExpiry]]] = None,
    ) -> tuple:
        """为单个期间生成V2数据：期间对比、供应商汇总、采购员汇总

        Args:
            expiry_index: 预加载的效期数据索引 {(product_id, period): [exipry...]}, 可选

        Returns:
            (comparison_count, supplier_count, buyer_count)
        """
        period_year, period_month = self._parse_period(period)
        prev_period = self._prev_period(period)
        yoy_period = f"{period_year - 1}-{period_month:02d}"

        # 从预加载索引获取该期间效期数据（或回退到单次查询）
        if expiry_index is not None:
            expiry_map: Dict[int, List[InventoryExpiry]] = {}
            for (pid, p), batches in expiry_index.items():
                if p == period:
                    expiry_map[pid] = batches
        else:
            expiry_stmt = select(InventoryExpiry).where(
                InventoryExpiry.project_id == project_id,
                InventoryExpiry.period == period,
                InventoryExpiry.status == 1,
            )
            expiries = (await db.execute(expiry_stmt)).scalars().all()
            expiry_map = {}
            for e in expiries:
                expiry_map.setdefault(e.product_id, []).append(e)

        # 删除该期间旧V2结果
        for model_cls in [InventorySupplierSummary, InventoryBuyerSummary, InventoryPeriodComparison]:
            del_stmt = delete(model_cls).where(
                model_cls.project_id == project_id,
                model_cls.period == period,
            )
            await db.execute(del_stmt)

        # 计算同环比 & 生成期间对比记录
        comparison_records = []
        supplier_data: Dict[str, Dict] = {}
        buyer_data: Dict[str, Dict] = {}

        for product in products:
            cur_ledger = ledger_index.get((product.id, period))
            prev_ledger = ledger_index.get((product.id, prev_period))
            yoy_ledger = ledger_index.get((product.id, yoy_period))

            cur_stock = cur_ledger.closing_stock_financial if cur_ledger else 0
            prev_stock = prev_ledger.closing_stock_financial if prev_ledger else 0
            yoy_stock = yoy_ledger.closing_stock_financial if yoy_ledger else 0

            cur_sales = cur_ledger.sales_current if cur_ledger else 0
            prev_sales = prev_ledger.sales_current if prev_ledger else 0
            yoy_sales = yoy_ledger.sales_current if yoy_ledger else 0

            cur_sales_cost = cur_ledger.sales_cost_current if cur_ledger else 0

            # 同环比
            yoy_stock_change = self._calc_change_rate(cur_stock, yoy_stock)
            mom_stock_change = self._calc_change_rate(cur_stock, prev_stock)
            yoy_sales_change = self._calc_change_rate(cur_sales, yoy_sales)
            mom_sales_change = self._calc_change_rate(cur_sales, prev_sales)

            # 库销比
            inv_sales_ratio = None
            if cur_sales and cur_sales > 0 and cur_stock and cur_stock > 0:
                inv_sales_ratio = round(cur_stock / cur_sales, 2)

            # 周转天数
            turnover_days = None
            if cur_ledger:
                costs = [cur_ledger.sales_cost_current or 0, cur_ledger.sales_cost_prev1 or 0, cur_ledger.sales_cost_prev2 or 0]
                avg_cost = sum(costs) / 3.0
                if avg_cost > 0 and cur_stock > 0:
                    turnover_days = round(cur_stock / (avg_cost / 90.0), 1)

            supplier_name = cur_ledger.supplier_name if cur_ledger else None
            buyer_name = cur_ledger.buyer_name if cur_ledger else None

            # 期间对比记录
            comp = InventoryPeriodComparison(
                project_id=project_id,
                period=period,
                product_id=product.id,
                product_code=product.product_code,
                product_name=product.product_name,
                category=product.category,
                supplier_name=supplier_name,
                buyer_name=buyer_name,
                closing_stock_financial=cur_stock,
                sales_current=cur_sales,
                sales_cost_current=cur_sales_cost,
                turnover_days=turnover_days,
                inventory_sales_ratio=inv_sales_ratio,
                yoy_stock_change=yoy_stock_change,
                mom_stock_change=mom_stock_change,
                yoy_sales_change=yoy_sales_change,
                mom_sales_change=mom_sales_change,
            )
            db.add(comp)
            comparison_records.append(comp)

            # 供应商聚合
            if supplier_name:
                sd = supplier_data.setdefault(supplier_name, {
                    "total_stock_balance": 0, "total_stock_count": 0,
                    "turnover_days_list": [], "total_expired": 0,
                    "total_near_expiry": 0, "sales_3m_list": [],
                })
                sd["total_stock_balance"] += cur_stock or 0
                sd["total_stock_count"] += 1
                if turnover_days is not None and turnover_days > 0:
                    sd["turnover_days_list"].append(turnover_days)
                batch_list = expiry_map.get(product.id, [])
                for batch in batch_list:
                    batch_amount = batch.amount or 0
                    months_exp = v1_service._calc_months_to_expiry(
                        batch.expiry_date,
                        datetime(period_year, period_month, 1),
                    )
                    if months_exp is not None and months_exp <= 0:
                        sd["total_expired"] += batch_amount
                    elif months_exp is not None and months_exp <= 6:
                        sd["total_near_expiry"] += batch_amount
                sales_3m = (cur_sales or 0)
                if prev_ledger:
                    sales_3m += (prev_ledger.sales_current or 0)
                prev2_period = self._prev_period(prev_period)
                prev2_ledger = ledger_index.get((product.id, prev2_period))
                if prev2_ledger:
                    sales_3m += (prev2_ledger.sales_current or 0)
                sd["sales_3m_list"].append(sales_3m / 3.0)

            # 采购员聚合
            if buyer_name:
                bd = buyer_data.setdefault(buyer_name, {
                    "total_stock_balance": 0, "total_sku_count": 0,
                    "turnover_days_list": [], "no_sales_count": 0,
                    "expired_count": 0, "near_expiry_count": 0,
                })
                bd["total_stock_balance"] += cur_stock or 0
                bd["total_sku_count"] += 1
                if turnover_days is not None and turnover_days > 0:
                    bd["turnover_days_list"].append(turnover_days)
                if (cur_sales_cost or 0) == 0 and (cur_stock or 0) > 0:
                    bd["no_sales_count"] += 1
                batch_list = expiry_map.get(product.id, [])
                has_expired = False
                has_near_expiry = False
                for batch in batch_list:
                    months_exp = v1_service._calc_months_to_expiry(
                        batch.expiry_date,
                        datetime(period_year, period_month, 1),
                    )
                    if months_exp is not None and months_exp <= 0:
                        has_expired = True
                    elif months_exp is not None and months_exp <= 6:
                        has_near_expiry = True
                if has_expired:
                    bd["expired_count"] += 1
                if has_near_expiry:
                    bd["near_expiry_count"] += 1

        # 持久化供应商汇总
        for sname, sd in supplier_data.items():
            avg_td = round(sum(sd["turnover_days_list"]) / len(sd["turnover_days_list"]), 1) if sd["turnover_days_list"] else None
            avg_s3m = round(sum(sd["sales_3m_list"]) / len(sd["sales_3m_list"]), 2) if sd["sales_3m_list"] else 0
            isr = None
            if avg_s3m > 0 and sd["total_stock_balance"] > 0:
                isr = round(sd["total_stock_balance"] / avg_s3m, 2)
            supplier_summary = InventorySupplierSummary(
                project_id=project_id,
                period=period,
                supplier_name=sname,
                total_stock_balance=round(sd["total_stock_balance"], 2),
                total_stock_count=sd["total_stock_count"],
                avg_turnover_days=avg_td,
                inventory_sales_ratio=isr,
                total_expired_amount=round(sd["total_expired"], 2),
                total_near_expiry_amount=round(sd["total_near_expiry"], 2),
                avg_sales_3m=round(avg_s3m, 2),
            )
            db.add(supplier_summary)

        # 持久化采购员汇总（含评分）
        for bname, bd in buyer_data.items():
            avg_td = round(sum(bd["turnover_days_list"]) / len(bd["turnover_days_list"]), 1) if bd["turnover_days_list"] else None
            total_sku = bd["total_sku_count"] or 1

            turnover_score = 100.0
            if avg_td is not None and avg_td > 0:
                if avg_td <= 30:    turnover_score = 100
                elif avg_td <= 60:  turnover_score = 90
                elif avg_td <= 90:  turnover_score = 80
                elif avg_td <= 120: turnover_score = 70
                elif avg_td <= 180: turnover_score = 50
                elif avg_td <= 360: turnover_score = 30
                else:               turnover_score = 10

            abnormal_count = bd["expired_count"] + bd["near_expiry_count"]
            expiry_score = max(0, min(100, 100 - (abnormal_count / total_sku * 100)))
            stocking_score = max(0, min(100, 100 - (bd["no_sales_count"] / total_sku * 100)))

            buyer_summary = InventoryBuyerSummary(
                project_id=project_id,
                period=period,
                buyer_name=bname,
                total_stock_balance=round(bd["total_stock_balance"], 2),
                total_sku_count=bd["total_sku_count"],
                avg_turnover_days=avg_td,
                no_sales_count=bd["no_sales_count"],
                expired_count=bd["expired_count"],
                near_expiry_count=bd["near_expiry_count"],
                turnover_score=round(turnover_score, 1),
                expiry_score=round(expiry_score, 1),
                stocking_score=round(stocking_score, 1),
            )
            db.add(buyer_summary)

        return len(comparison_records), len(supplier_data), len(buyer_data)

    # ==================== 公司层 KPI ====================

    async def get_company_kpi(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """公司层核心KPI卡片（含同比）"""
        # 当期汇总
        stmt = select(InventorySummary).where(
            InventorySummary.project_id == project_id,
            InventorySummary.period == period,
            InventorySummary.status == 1,
        )
        summary = (await db.execute(stmt)).scalar_one_or_none()

        if not summary:
            return {
                "total_products": 0, "total_closing_stock": 0,
                "total_sales": 0, "total_purchases": 0,
                "avg_turnover_days": None, "avg_inventory_sales_ratio": None,
                "no_sales_count": 0, "near_expiry_count": 0,
                "yoy_stock_change": None, "yoy_sales_change": None,
            }

        # 当期总销售额 & 总采购额
        agg_stmt = select(
            func.sum(InventoryLedger.sales_current).label("total_sales"),
            func.sum(InventoryLedger.purchases_current).label("total_purchases"),
        ).where(
            InventoryLedger.project_id == project_id,
            InventoryLedger.period == period,
            InventoryLedger.status == 1,
        )
        agg = (await db.execute(agg_stmt)).one()
        total_sales = agg.total_sales or 0
        total_purchases = agg.total_purchases or 0

        # 库销比
        avg_isr = None
        if total_sales > 0 and (summary.total_closing_stock_financial or 0) > 0:
            avg_isr = round(summary.total_closing_stock_financial / total_sales, 2)

        # 同比
        period_year, period_month = self._parse_period(period)
        yoy_period = f"{period_year - 1}-{period_month:02d}"
        yoy_stmt = select(InventorySummary).where(
            InventorySummary.project_id == project_id,
            InventorySummary.period == yoy_period,
            InventorySummary.status == 1,
        )
        yoy_summary = (await db.execute(yoy_stmt)).scalar_one_or_none()

        yoy_stock_change = None
        yoy_sales_change = None
        if yoy_summary and yoy_summary.total_closing_stock_financial:
            yoy_stock_change = self._calc_change_rate(
                summary.total_closing_stock_financial, yoy_summary.total_closing_stock_financial
            )
        # 同期销售
        yoy_agg_stmt = select(
            func.sum(InventoryLedger.sales_current).label("total_sales"),
        ).where(
            InventoryLedger.project_id == project_id,
            InventoryLedger.period == yoy_period,
            InventoryLedger.status == 1,
        )
        yoy_agg = (await db.execute(yoy_agg_stmt)).one()
        yoy_sales = yoy_agg.total_sales or 0
        if yoy_sales > 0:
            yoy_sales_change = self._calc_change_rate(total_sales, yoy_sales)

        return {
            "total_products": summary.total_products or 0,
            "total_closing_stock": summary.total_closing_stock_financial or 0,
            "total_sales": round(total_sales, 2),
            "total_purchases": round(total_purchases, 2),
            "avg_turnover_days": summary.avg_turnover_days,
            "avg_inventory_sales_ratio": avg_isr,
            "no_sales_count": summary.no_sales_count or 0,
            "near_expiry_count": summary.near_expiry_count or 0,
            "yoy_stock_change": yoy_stock_change,
            "yoy_sales_change": yoy_sales_change,
        }

    # ==================== 模块1: 公司整体层 ====================

    async def get_company_overview(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """数据总览：分品类、分周转类型的库存余额及同环比"""
        period_year, period_month = self._parse_period(period)
        prev_period = self._prev_period(period)
        yoy_period = f"{period_year - 1}-{period_month:02d}"

        # 当期分析结果
        cur_stmt = select(InventoryAnalysisResult).where(
            InventoryAnalysisResult.project_id == project_id,
            InventoryAnalysisResult.period == period,
            InventoryAnalysisResult.status == 1,
        )
        cur_results = (await db.execute(cur_stmt)).scalars().all()

        # 上期 & 去年同期汇总（从summary表取）
        prev_summary = await self._get_summary(db, project_id, prev_period)
        yoy_summary = await self._get_summary(db, project_id, yoy_period)

        # 分品类
        cat_map: Dict[str, Dict] = {}
        for r in cur_results:
            cat = r.category or "未分类"
            if cat not in cat_map:
                cat_map[cat] = {
                    "category": cat, "stock_balance": 0, "sales_amount": 0,
                    "turnover_days_list": [], "stock_count": 0,
                }
            cat_map[cat]["stock_balance"] += r.closing_stock_financial or 0
            cat_map[cat]["sales_amount"] += r.sales_current or 0
            cat_map[cat]["stock_count"] += 1
            if r.turnover_days is not None and r.turnover_days > 0:
                cat_map[cat]["turnover_days_list"].append(r.turnover_days)

        total_stock = sum(cm["stock_balance"] for cm in cat_map.values()) or 1
        category_rows = []
        for cat, cm in cat_map.items():
            avg_td = round(sum(cm["turnover_days_list"]) / len(cm["turnover_days_list"]), 1) if cm["turnover_days_list"] else None
            isr = round(cm["stock_balance"] / cm["sales_amount"], 2) if cm["sales_amount"] and cm["sales_amount"] > 0 else None
            category_rows.append({
                "category": cat,
                "stock_balance": round(cm["stock_balance"], 2),
                "stock_ratio": round(cm["stock_balance"] / total_stock * 100, 2),
                "sales_amount": round(cm["sales_amount"], 2),
                "turnover_days": avg_td,
                "inventory_sales_ratio": isr,
            })

        return {
            "category_rows": sorted(category_rows, key=lambda x: x["stock_balance"], reverse=True),
            "total_stock": round(total_stock, 2),
            "total_sales": round(sum(cm["sales_amount"] for cm in cat_map.values()), 2),
        }

    async def get_company_trend(
        self, db: AsyncSession, project_id: int, months: int = 6
    ) -> List[Dict[str, Any]]:
        """趋势分析：近N月库存/销售/周转趋势"""
        # 获取最近N个月的汇总
        stmt = select(InventorySummary).where(
            InventorySummary.project_id == project_id,
            InventorySummary.status == 1,
        ).order_by(InventorySummary.period.desc()).limit(months)
        summaries = (await db.execute(stmt)).scalars().all()

        if not summaries:
            return []

        # 一次性查询所有期间的销售聚合（避免 N+1 查询）
        period_list = [s.period for s in summaries]
        sales_agg_stmt = select(
            InventoryLedger.period,
            func.sum(InventoryLedger.sales_current).label("total_sales"),
        ).where(
            InventoryLedger.project_id == project_id,
            InventoryLedger.period.in_(period_list),
            InventoryLedger.status == 1,
        ).group_by(InventoryLedger.period)
        sales_rows = (await db.execute(sales_agg_stmt)).all()
        sales_map = {row.period: (row.total_sales or 0) for row in sales_rows}

        result = []
        for s in reversed(summaries):
            total_sales = sales_map.get(s.period, 0)
            isr = None
            if total_sales > 0 and (s.total_closing_stock_financial or 0) > 0:
                isr = round(s.total_closing_stock_financial / total_sales, 2)

            result.append({
                "period": s.period,
                "stock_balance": s.total_closing_stock_financial or 0,
                "sales_amount": round(total_sales, 2),
                "turnover_days": s.avg_turnover_days,
                "inventory_sales_ratio": isr,
            })
        return result

    async def get_company_insights(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """分析结论：问题洞察 + 行动项"""
        insights = []

        # 检查汇总数据
        summary = await self._get_summary(db, project_id, period)
        if not summary:
            return {"insights": []}

        # 不动销占比
        total_products = summary.get("total_products", 0) or 1
        no_sales = summary.get("no_sales_count", 0)
        no_sales_ratio = no_sales / total_products * 100
        if no_sales_ratio > 20:
            insights.append({
                "type": "risk", "title": "不动销品占比偏高",
                "description": f"不动销品{no_sales}个，占比{no_sales_ratio:.1f}%，超过20%警戒线",
                "action": "建议对不动销品进行清理或促销处理",
            })

        # 近效期
        near_expiry = summary.get("near_expiry_count", 0)
        if near_expiry > 0:
            insights.append({
                "type": "warning", "title": "存在近效期商品",
                "description": f"近效期品{near_expiry}个，需关注跌价风险",
                "action": "建议检查供应商退换货政策，及时处理",
            })

        # 库存同比变化
        period_year, period_month = self._parse_period(period)
        yoy_period = f"{period_year - 1}-{period_month:02d}"
        yoy_summary = await self._get_summary(db, project_id, yoy_period)
        if yoy_summary and yoy_summary.get("total_closing_stock_financial"):
            change = self._calc_change_rate(
                summary.get("total_closing_stock_financial", 0),
                yoy_summary["total_closing_stock_financial"],
            )
            if change is not None and change > 30:
                insights.append({
                    "type": "warning", "title": "库存同比大幅增长",
                    "description": f"库存同比增长{change:.1f}%，需关注库存积压风险",
                    "action": "建议分析增长品类，优化采购计划",
                })

        if not insights:
            insights.append({
                "type": "info", "title": "库存状态良好",
                "description": "当前未发现明显风险信号",
                "action": None,
            })

        return {"insights": insights}

    # ==================== 模块2: 供应商分析 ====================

    async def get_supplier_overview(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """供应商维度库存数据总览"""
        stmt = select(InventorySupplierSummary).where(
            InventorySupplierSummary.project_id == project_id,
            InventorySupplierSummary.period == period,
            InventorySupplierSummary.status == 1,
        ).order_by(InventorySupplierSummary.total_stock_balance.desc())
        results = (await db.execute(stmt)).scalars().all()
        return {"suppliers": [self._supplier_to_dict(s) for s in results]}

    async def get_supplier_backlog(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """库存积压：库销比>3且余额TOP50取前10"""
        stmt = select(InventorySupplierSummary).where(
            InventorySupplierSummary.project_id == project_id,
            InventorySupplierSummary.period == period,
            InventorySupplierSummary.status == 1,
            InventorySupplierSummary.inventory_sales_ratio > 3,
        ).order_by(InventorySupplierSummary.total_stock_balance.desc()).limit(10)
        results = (await db.execute(stmt)).scalars().all()
        return {"backlog": [self._supplier_to_dict(s) for s in results]}

    async def get_supplier_abnormal_age(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """异常库龄：过期+六个月内余额TOP10"""
        stmt = select(InventorySupplierSummary).where(
            InventorySupplierSummary.project_id == project_id,
            InventorySupplierSummary.period == period,
            InventorySupplierSummary.status == 1,
        ).order_by(
            (InventorySupplierSummary.total_expired_amount + InventorySupplierSummary.total_near_expiry_amount).desc()
        ).limit(10)
        results = (await db.execute(stmt)).scalars().all()
        return {"abnormal_age": [self._supplier_to_dict(s) for s in results]}

    async def get_supplier_hot_selling(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """畅销备货：近3月平均销售TOP10供应商"""
        stmt = select(InventorySupplierSummary).where(
            InventorySupplierSummary.project_id == project_id,
            InventorySupplierSummary.period == period,
            InventorySupplierSummary.status == 1,
        ).order_by(InventorySupplierSummary.avg_sales_3m.desc()).limit(10)
        results = (await db.execute(stmt)).scalars().all()
        return {"hot_selling": [self._supplier_to_dict(s) for s in results]}

    async def get_supplier_trend(
        self, db: AsyncSession, project_id: int, supplier_name: str, months: int = 6
    ) -> List[Dict[str, Any]]:
        """单供应商库存趋势"""
        stmt = select(InventorySupplierSummary).where(
            InventorySupplierSummary.project_id == project_id,
            InventorySupplierSummary.supplier_name == supplier_name,
            InventorySupplierSummary.status == 1,
        ).order_by(InventorySupplierSummary.period.desc()).limit(months)
        results = (await db.execute(stmt)).scalars().all()
        return [
            {
                "period": s.period,
                "stock_balance": s.total_stock_balance or 0,
                "stock_count": s.total_stock_count or 0,
                "avg_turnover_days": s.avg_turnover_days,
                "turnover_days": s.avg_turnover_days,
                "inventory_sales_ratio": s.inventory_sales_ratio,
                "avg_sales_3m": s.avg_sales_3m or 0,
                "sales_amount": s.avg_sales_3m or 0,
            }
            for s in reversed(results)
        ]

    # ==================== 模块3: 采购员业绩 ====================

    async def get_buyer_performance(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Dict[str, Any]:
        """采购员业绩评估（周转/效期/备货评分）"""
        stmt = select(InventoryBuyerSummary).where(
            InventoryBuyerSummary.project_id == project_id,
            InventoryBuyerSummary.period == period,
            InventoryBuyerSummary.status == 1,
        ).order_by(InventoryBuyerSummary.total_stock_balance.desc())
        results = (await db.execute(stmt)).scalars().all()

        buyers = []
        for b in results:
            total_score = round(
                ((b.turnover_score or 0) + (b.expiry_score or 0) + (b.stocking_score or 0)) / 3.0, 1
            )
            buyers.append({
                "buyer_name": b.buyer_name,
                "stock_balance": b.total_stock_balance or 0,
                "sku_count": b.total_sku_count or 0,
                "turnover_days": b.avg_turnover_days,
                "no_sales_count": b.no_sales_count or 0,
                "expired_count": b.expired_count or 0,
                "near_expiry_count": b.near_expiry_count or 0,
                "turnover_score": b.turnover_score,
                "expiry_score": b.expiry_score,
                "stocking_score": b.stocking_score,
                "total_score": total_score,
            })
        return {"buyers": buyers}

    # ==================== 模块4: 核心SKU ====================

    async def get_sku_tops(
        self, db: AsyncSession, project_id: int, period: str, top_n: int = 10
    ) -> Dict[str, List[Dict[str, Any]]]:
        """TOP10: 畅销品/慢周转不动销/过期近效期/财管差"""
        stmt = select(InventoryAnalysisResult).where(
            InventoryAnalysisResult.project_id == project_id,
            InventoryAnalysisResult.period == period,
            InventoryAnalysisResult.status == 1,
        )
        results = (await db.execute(stmt)).scalars().all()

        # 畅销品 TOP: 按销售额降序
        best_selling = heapq.nlargest(top_n, results, key=lambda r: r.sales_current or 0)

        # 慢周转/不动销 TOP: 按周转天数降序（含不动销）
        slow_candidates = [r for r in results if r.turnover_type in ("慢周转", "不动销")]
        slow_moving = heapq.nlargest(top_n, slow_candidates, key=lambda r: r.turnover_days or 0)

        # 过期/近效期 TOP: 按净跌价降序
        near_expiry = heapq.nlargest(top_n, results, key=lambda r: r.net_depreciation or 0)

        # 财管差 TOP: 按stock_diff绝对值降序
        stock_diff = heapq.nlargest(top_n, results, key=lambda r: abs(r.stock_diff or 0))

        return {
            "best_selling": [self._sku_top_dict(r) for r in best_selling],
            "slow_moving": [self._sku_top_dict(r) for r in slow_moving],
            "near_expiry": [self._sku_top_dict(r) for r in near_expiry],
            "stock_diff": [self._sku_top_dict(r) for r in stock_diff],
        }

    async def get_sku_trend(
        self, db: AsyncSession, project_id: int, product_id: int, months: int = 6
    ) -> List[Dict[str, Any]]:
        """单SKU库存趋势"""
        stmt = select(InventoryPeriodComparison).where(
            InventoryPeriodComparison.project_id == project_id,
            InventoryPeriodComparison.product_id == product_id,
            InventoryPeriodComparison.status == 1,
        ).order_by(InventoryPeriodComparison.period.desc()).limit(months)
        results = (await db.execute(stmt)).scalars().all()
        return [
            {
                "period": c.period,
                "stock_balance": c.closing_stock_financial or 0,
                "sales_amount": c.sales_current or 0,
                "turnover_days": c.turnover_days,
                "inventory_sales_ratio": c.inventory_sales_ratio,
                "yoy_stock_change": c.yoy_stock_change,
                "mom_stock_change": c.mom_stock_change,
                "yoy_sales_change": c.yoy_sales_change,
                "mom_sales_change": c.mom_sales_change,
            }
            for c in reversed(results)
        ]

    # ==================== 期间对比列表 ====================

    async def get_period_comparison_list(
        self,
        db: AsyncSession,
        project_id: int,
        period: str,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
    ) -> Tuple[List[InventoryPeriodComparison], int]:
        """获取期间对比明细列表"""
        stmt = select(InventoryPeriodComparison).where(
            InventoryPeriodComparison.project_id == project_id,
            InventoryPeriodComparison.period == period,
            InventoryPeriodComparison.status == 1,
        )
        if keyword:
            stmt = stmt.where(
                (InventoryPeriodComparison.product_code.contains(keyword))
                | (InventoryPeriodComparison.product_name.contains(keyword))
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar() or 0

        stmt = (
            stmt.order_by(InventoryPeriodComparison.closing_stock_financial.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await db.execute(stmt)
        return result.scalars().all(), total

    # ==================== 辅助方法 ====================

    @staticmethod
    def _parse_period(period: str) -> Tuple[int, int]:
        """解析期间字符串，返回 (year, month)

        Raises:
            ValueError: 期间格式不合法（非 YYYY-MM 或月份越界）
        """
        parts = period.split("-")
        if len(parts) != 2:
            raise ValueError(f"期间格式应为 YYYY-MM，实际为: {period}")
        try:
            year, month = int(parts[0]), int(parts[1])
        except ValueError:
            raise ValueError(f"期间包含非数字字符: {period}")
        if not (1 <= month <= 12):
            raise ValueError(f"月份应为 01-12，实际为: {month}")
        return year, month

    @staticmethod
    def _build_period_list(period: str, months: int) -> List[str]:
        """构建从period往前推months个月的期间列表"""
        year, month = V2InventoryAnalysisService._parse_period(period)
        periods = []
        for i in range(months):
            y = year
            m = month - i
            while m <= 0:
                m += 12
                y -= 1
            periods.append(f"{y}-{m:02d}")
        return periods

    @staticmethod
    def _prev_period(period: str) -> str:
        """获取上一期"""
        year, month = V2InventoryAnalysisService._parse_period(period)
        month -= 1
        if month <= 0:
            month = 12
            year -= 1
        return f"{year}-{month:02d}"

    @staticmethod
    def _calc_change_rate(current: Optional[float], base: Optional[float]) -> Optional[float]:
        """计算变化率 (%)"""
        if base is None or base == 0 or current is None:
            return None
        return round((current - base) / abs(base) * 100, 2)

    @staticmethod
    def _supplier_to_dict(s: InventorySupplierSummary) -> Dict[str, Any]:
        return {
            "supplier_name": s.supplier_name,
            "stock_balance": s.total_stock_balance or 0,
            "stock_count": s.total_stock_count or 0,
            "turnover_days": s.avg_turnover_days,
            "inventory_sales_ratio": s.inventory_sales_ratio,
            "expired_amount": s.total_expired_amount or 0,
            "near_expiry_amount": s.total_near_expiry_amount or 0,
            "avg_sales_3m": s.avg_sales_3m or 0,
        }

    @staticmethod
    def _sku_top_dict(r: InventoryAnalysisResult) -> Dict[str, Any]:
        closing = r.closing_stock_financial or 0
        # 从效期分段推导过期/近效期金额
        expired_amt = closing if r.expiry_segment == "已过期" else 0
        near_expiry_amt = closing if r.expiry_segment == "0-6个月" else 0
        return {
            "product_id": r.product_id,
            "product_code": r.product_code,
            "product_name": r.product_name,
            "category": r.category,
            "supplier_name": r.supplier_name,
            "closing_stock": closing,
            "stock_balance": closing,
            "sales_amount": r.sales_current or 0,
            "turnover_days": r.turnover_days,
            "inventory_sales_ratio": r.inventory_sales_ratio,
            "months_to_expiry": r.months_to_expiry,
            "stock_diff": r.stock_diff,
            "near_expiry_amount": near_expiry_amt,
            "expired_amount": expired_amt,
        }

    async def _get_summary(
        self, db: AsyncSession, project_id: int, period: str
    ) -> Optional[Dict[str, Any]]:
        """获取汇总数据（内部用）"""
        stmt = select(InventorySummary).where(
            InventorySummary.project_id == project_id,
            InventorySummary.period == period,
            InventorySummary.status == 1,
        )
        summary = (await db.execute(stmt)).scalar_one_or_none()
        if not summary:
            return None
        return {
            "total_products": summary.total_products,
            "total_closing_stock_financial": summary.total_closing_stock_financial,
            "no_sales_count": summary.no_sales_count,
            "near_expiry_count": summary.near_expiry_count,
        }


# 服务实例（API层直接引用）
inventory_product_service = InventoryProductService()
inventory_ledger_service = InventoryLedgerService()
inventory_expiry_service = InventoryExpiryService()
inventory_analysis_service = InventoryAnalysisService()
v2_inventory_analysis_service = V2InventoryAnalysisService()
