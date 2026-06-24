"""
V2库存分析 端到端测试脚本
功能: 创建测试数据 → 运行V2计算 → 验证各API端点
"""
import asyncio
import sys
import os

# 将 backend 目录加入路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import text
from app.db.session import AsyncSessionCore, engine_core
from app.services.inventory_analysis import v2_inventory_analysis_service


async def ensure_test_data(db):
    """确保测试数据存在（幂等）"""

    # ========== 1. 检查 & 插入 client ==========
    row = (await db.execute(text("SELECT id FROM client WHERE client_name='测试被审计单位A'"))).fetchone()
    if row:
        client_id = row[0]
        print(f"[OK] client 已存在, id={client_id}")
    else:
        await db.execute(text("""
            INSERT INTO client (firm_id, client_name, unified_credit_code, industry, enterprise_scale, status, created_at, updated_at)
            VALUES (1, '测试被审计单位A', '91320000MA1TEST001', '批发和零售业', 2, 1, NOW(), NOW())
        """))
        await db.flush()
        client_id = (await db.execute(text("SELECT LAST_INSERT_ID()"))).fetchone()[0]
        print(f"[OK] client 创建成功, id={client_id}")

    # ========== 2. 检查 & 插入 audit_project ==========
    row = (await db.execute(text("SELECT id FROM audit_project WHERE project_code='INV-TEST-001'"))).fetchone()
    if row:
        project_id = row[0]
        print(f"[OK] audit_project 已存在, id={project_id}")
    else:
        await db.execute(text(f"""
            INSERT INTO audit_project (firm_id, client_id, project_code, project_name, project_type, project_status, status, created_at, updated_at)
            VALUES (1, {client_id}, 'INV-TEST-001', '库存分析测试项目', 1, 2, 1, NOW(), NOW())
        """))
        await db.flush()
        project_id = (await db.execute(text("SELECT LAST_INSERT_ID()"))).fetchone()[0]
        print(f"[OK] audit_project 创建成功, id={project_id}")

    # ========== 3. 检查 & 插入 inventory_product ==========
    cnt = (await db.execute(text(f"SELECT COUNT(*) FROM inventory_product WHERE project_id={project_id}"))).fetchone()[0]
    if cnt > 0:
        print(f"[OK] inventory_product 已有 {cnt} 条记录")
    else:
        products = [
            ("SKU-001", "蒙牛纯牛奶250ml", "乳制品", "蒙牛", "250ml*24", "箱"),
            ("SKU-002", "伊利安慕希酸奶205g", "乳制品", "伊利", "205g*12", "箱"),
            ("SKU-003", "农夫山泉矿泉水550ml", "饮料", "农夫山泉", "550ml*24", "箱"),
            ("SKU-004", "可口可乐330ml", "饮料", "可口可乐", "330ml*24", "箱"),
            ("SKU-005", "康师傅方便面经典牛肉", "方便食品", "康师傅", "108g*24", "箱"),
            ("SKU-006", "旺旺雪饼84g", "休闲零食", "旺旺", "84g*20", "箱"),
            ("SKU-007", "洽洽瓜子原味108g", "休闲零食", "洽洽", "108g*20", "箱"),
            ("SKU-008", "金龙鱼调和油5L", "粮油", "金龙鱼", "5L*4", "箱"),
            ("SKU-009", "海天酱油500ml", "调味品", "海天", "500ml*12", "箱"),
            ("SKU-010", "双汇火腿肠40g*10", "肉制品", "双汇", "40g*10*20", "箱"),
            ("SKU-011", "光明莫斯利安酸奶", "乳制品", "光明", "200g*12", "箱"),
            ("SKU-012", "统一冰红茶500ml", "饮料", "统一", "500ml*24", "箱"),
            ("SKU-013", "三只松鼠坚果礼盒", "休闲零食", "三只松鼠", "750g*1", "盒"),
            ("SKU-014", "福临门大米10kg", "粮油", "福临门", "10kg*1", "袋"),
            ("SKU-015", "老干妈辣酱280g", "调味品", "老干妈", "280g*12", "箱"),
        ]
        for code, name, cat, brand, spec, unit in products:
            await db.execute(text(f"""
                INSERT INTO inventory_product (project_id, product_code, product_name, category, brand, specification, unit, status, created_at, updated_at)
                VALUES ({project_id}, '{code}', '{name}', '{cat}', '{brand}', '{spec}', '{unit}', 1, NOW(), NOW())
            """))
        await db.flush()
        print(f"[OK] inventory_product 插入 {len(products)} 条")

    # ========== 4. 获取所有 product_id ==========
    rows = (await db.execute(text(f"SELECT id, product_code FROM inventory_product WHERE project_id={project_id} AND status=1"))).fetchall()
    product_map = {r[1]: r[0] for r in rows}

    # ========== 5. 检查 & 插入 inventory_ledger (6个期间) ==========
    existing_periods = (await db.execute(text(
        f"SELECT DISTINCT period FROM inventory_ledger WHERE project_id={project_id}"
    ))).fetchall()
    existing_periods = {r[0] for r in existing_periods}

    periods = ["2024-10", "2024-11", "2024-12", "2025-01", "2025-02", "2025-03"]
    missing_periods = [p for p in periods if p not in existing_periods]

    if not missing_periods:
        print(f"[OK] inventory_ledger 6个期间数据已存在")
    else:
        print(f"[INFO] 需要插入期间: {missing_periods}")

        # 供应商 & 采购员映射
        supplier_map = {
            "SKU-001": "蒙牛乳业经销商", "SKU-002": "伊利集团经销商", "SKU-003": "农夫山泉经销商",
            "SKU-004": "中粮可口可乐", "SKU-005": "康师傅经销商", "SKU-006": "旺旺食品经销商",
            "SKU-007": "洽洽食品经销商", "SKU-008": "益海嘉里经销商", "SKU-009": "海天味业经销商",
            "SKU-010": "双汇经销商", "SKU-011": "光明乳业经销商", "SKU-012": "统一经销商",
            "SKU-013": "三只松鼠经销商", "SKU-014": "中粮米业经销商", "SKU-015": "老干妈经销商",
        }
        buyer_map = {
            "SKU-001": "张采购", "SKU-002": "张采购", "SKU-003": "李采购",
            "SKU-004": "李采购", "SKU-005": "王采购", "SKU-006": "王采购",
            "SKU-007": "王采购", "SKU-008": "赵采购", "SKU-009": "赵采购",
            "SKU-010": "赵采购", "SKU-011": "张采购", "SKU-012": "李采购",
            "SKU-013": "王采购", "SKU-014": "赵采购", "SKU-015": "赵采购",
        }

        # 模拟数据: 每个SKU每个期间的进销存
        import random
        random.seed(42)

        # 基础销售量（月均）
        base_sales = {
            "SKU-001": 50000, "SKU-002": 42000, "SKU-003": 35000, "SKU-004": 38000,
            "SKU-005": 28000, "SKU-006": 18000, "SKU-007": 15000, "SKU-008": 65000,
            "SKU-009": 12000, "SKU-010": 22000, "SKU-011": 30000, "SKU-012": 32000,
            "SKU-013": 8000, "SKU-014": 55000, "SKU-015": 9000,
        }

        # 基础库存量
        base_stock = {
            "SKU-001": 120000, "SKU-002": 95000, "SKU-003": 80000, "SKU-004": 90000,
            "SKU-005": 70000, "SKU-006": 45000, "SKU-007": 38000, "SKU-008": 150000,
            "SKU-009": 30000, "SKU-010": 55000, "SKU-011": 75000, "SKU-012": 72000,
            "SKU-013": 20000, "SKU-014": 130000, "SKU-015": 22000,
        }

        period_idx = {p: i for i, p in enumerate(periods)}

        for period in missing_periods:
            idx = period_idx[period]
            # 季节性系数 (10月~3月: 前高后低)
            season = [1.1, 1.2, 1.3, 0.9, 0.85, 0.8]

            for code in product_map:
                pid = product_map[code]
                s = supplier_map[code]
                b = buyer_map[code]
                bs = base_sales[code]
                bst = base_stock[code]

                # 当月销售额
                sales_cur = round(bs * season[idx] * random.uniform(0.85, 1.15), 2)
                # 前1月销售额
                if idx > 0:
                    sales_p1 = round(bs * season[idx-1] * random.uniform(0.85, 1.15), 2)
                else:
                    sales_p1 = round(bs * 1.0 * random.uniform(0.85, 1.15), 2)
                # 前2月销售额
                if idx > 1:
                    sales_p2 = round(bs * season[idx-2] * random.uniform(0.85, 1.15), 2)
                else:
                    sales_p2 = round(bs * 1.0 * random.uniform(0.85, 1.15), 2)

                # 销售成本 (毛利 ~30%)
                cost_cur = round(sales_cur * 0.7, 2)
                cost_p1 = round(sales_p1 * 0.7, 2)
                cost_p2 = round(sales_p2 * 0.7, 2)

                # 采购额
                purchases_cur = round(sales_cur * random.uniform(0.9, 1.3), 2)
                purchases_p1 = round(sales_p1 * random.uniform(0.9, 1.3), 2)
                purchases_p2 = round(sales_p2 * random.uniform(0.9, 1.3), 2)

                # 期末库存 (财务口径)
                closing_fin = round(bst * season[idx] * random.uniform(0.7, 1.3), 2)
                # 期末库存 (业务口径 = 财务口径 + 小差异)
                closing_bus = round(closing_fin * random.uniform(0.98, 1.02), 2)
                # 期初库存
                opening_fin = round(closing_fin * random.uniform(0.8, 1.1), 2)
                opening_bus = round(opening_fin * random.uniform(0.98, 1.02), 2)

                await db.execute(text(f"""
                    INSERT INTO inventory_ledger
                    (project_id, product_id, period, opening_stock_financial, opening_stock_business,
                     purchases_current, purchases_prev1, purchases_prev2,
                     sales_current, sales_prev1, sales_prev2,
                     sales_cost_current, sales_cost_prev1, sales_cost_prev2,
                     closing_stock_financial, closing_stock_business,
                     supplier_name, buyer_name, status, created_at, updated_at)
                    VALUES
                    ({project_id}, {pid}, '{period}', {opening_fin}, {opening_bus},
                     {purchases_cur}, {purchases_p1}, {purchases_p2},
                     {sales_cur}, {sales_p1}, {sales_p2},
                     {cost_cur}, {cost_p1}, {cost_p2},
                     {closing_fin}, {closing_bus},
                     '{s}', '{b}', 1, NOW(), NOW())
                """))

            await db.flush()
            print(f"  [OK] 期间 {period} 台账数据插入完成 (15条)")

    # ========== 6. 检查 & 插入 inventory_expiry (全部6个期间) ==========
    all_periods = ["2024-10", "2024-11", "2024-12", "2025-01", "2025-02", "2025-03"]
    existing_expiry_periods = (await db.execute(text(
        f"SELECT DISTINCT period FROM inventory_expiry WHERE project_id={project_id}"
    ))).fetchall()
    existing_expiry_periods = {r[0] for r in existing_expiry_periods}
    missing_expiry = [p for p in all_periods if p not in existing_expiry_periods]

    if not missing_expiry:
        total_cnt = (await db.execute(text(f"SELECT COUNT(*) FROM inventory_expiry WHERE project_id={project_id}"))).fetchone()[0]
        print(f"[OK] inventory_expiry 全部期间数据已存在 ({total_cnt} 条)")
    else:
        # 清理旧的不完整效期数据，重新生成全部期间
        if existing_expiry_periods:
            await db.execute(text(f"DELETE FROM inventory_expiry WHERE project_id={project_id}"))
            print(f"[INFO] 清理旧效期数据 ({len(existing_expiry_periods)} 个期间)")
            missing_expiry = all_periods
        # 部分SKU设置效期批次（含已过期、近效期、正常）
        # 每个期间的过期日期相对于该期间动态计算
        from datetime import datetime, timedelta
        import calendar

        base_expiry_data = [
            # (SKU, batch_suffix, 月份偏移(相对expiry月), qty, amt_base, supplier, returnable)
            # 正常批次 (24个月后过期)
            ("SKU-001", "B-NORMAL-01", 24, 5000, 12500, "蒙牛乳业经销商", 0),
            ("SKU-001", "B-NORMAL-02", 18, 3000, 7500, "蒙牛乳业经销商", 0),
            # 近效期批次 (5个月后过期)
            ("SKU-002", "B-NEAR-01", 5, 2000, 5200, "伊利集团经销商", 0),
            ("SKU-002", "B-NORMAL-03", 12, 4000, 10400, "伊利集团经销商", 0),
            # 正常
            ("SKU-003", "B-NORMAL-04", 20, 6000, 7200, "农夫山泉经销商", 0),
            # 已过期批次 (过期于该期间前2个月)
            ("SKU-005", "B-EXPIRED-01", -2, 1500, 4200, "康师傅经销商", 1),
            ("SKU-005", "B-NORMAL-05", 15, 3000, 8400, "康师傅经销商", 0),
            # 近效期 (3个月后过期)
            ("SKU-006", "B-NEAR-02", 3, 1000, 2600, "旺旺食品经销商", 0),
            # 正常
            ("SKU-008", "B-NORMAL-06", 22, 8000, 72000, "益海嘉里经销商", 0),
            # 已过期
            ("SKU-009", "B-EXPIRED-02", -1, 500, 1000, "海天味业经销商", 1),
            # 正常 + 近效期
            ("SKU-011", "B-NORMAL-07", 14, 2500, 7500, "光明乳业经销商", 0),
            ("SKU-011", "B-NEAR-03", 4, 1500, 4500, "光明乳业经销商", 0),
            # 正常
            ("SKU-013", "B-NORMAL-08", 16, 1200, 4800, "三只松鼠经销商", 0),
        ]

        for period in missing_expiry:
            py, pm = map(int, period.split("-"))
            period_date = datetime(py, pm, 1)
            batch_idx = 0
            for code, batch_suffix, month_offset, qty, amt_base, supplier, returnable in base_expiry_data:
                pid = product_map[code]
                # 计算过期日期 = 当期 + month_offset 个月
                exp_month = pm + month_offset
                exp_year = py
                while exp_month > 12:
                    exp_month -= 12
                    exp_year += 1
                while exp_month < 1:
                    exp_month += 12
                    exp_year -= 1
                last_day = calendar.monthrange(exp_year, exp_month)[1]
                exp_date = f"{exp_year}-{exp_month:02d}-{last_day:02d}"

                batch_no = f"{batch_suffix}-{period}"
                # 随机波动金额
                import random
                random.seed(hash(f"{code}{period}{batch_suffix}"))
                amt = round(amt_base * random.uniform(0.9, 1.1), 2)

                await db.execute(text(f"""
                    INSERT INTO inventory_expiry
                    (project_id, product_id, period, batch_no, expiry_date, quantity, amount, supplier_name, supplier_returnable, status, created_at, updated_at)
                    VALUES ({project_id}, {pid}, '{period}', '{batch_no}', '{exp_date}', {qty}, {amt}, '{supplier}', {returnable}, 1, NOW(), NOW())
                """))
                batch_idx += 1

            await db.flush()
            print(f"  [OK] 期间 {period} 效期数据插入完成 ({batch_idx} 条)")

        print(f"[OK] inventory_expiry 全部期间效期数据插入完成")

    await db.commit()
    print("\n========== 测试数据准备完成 ==========\n")
    return project_id


async def run_v2_calculation(project_id: int):
    """运行V2计算"""
    print("========== 运行 V2 计算 ==========")
    async with AsyncSessionCore() as db:
        try:
            result = await v2_inventory_analysis_service.calculate_v2(
                db, project_id, "2025-03", periods_range=6, top_n=10
            )
            await db.commit()
            print(f"[OK] V2 计算完成!")
            print(f"  - V1结果: {result.get('v1_result', {})}")
            print(f"  - 期间对比记录数: {result.get('period_comparison_count', 0)}")
            print(f"  - 供应商汇总数: {result.get('supplier_summary_count', 0)}")
            print(f"  - 采购员汇总数: {result.get('buyer_summary_count', 0)}")
            return True
        except Exception as e:
            await db.rollback()
            print(f"[FAIL] V2 计算出错: {e}")
            import traceback
            traceback.print_exc()
            return False


async def verify_v2_endpoints(project_id: int):
    """验证V2各API端点数据"""
    print("\n========== 验证 V2 API 数据 ==========\n")
    async with AsyncSessionCore() as db:
        # 1. 公司KPI
        kpi = await v2_inventory_analysis_service.get_company_kpi(db, project_id, "2025-03")
        print(f"[1] 公司KPI:")
        for k, v in kpi.items():
            print(f"    {k}: {v}")

        # 2. 公司总览
        overview = await v2_inventory_analysis_service.get_company_overview(db, project_id, "2025-03")
        print(f"\n[2] 公司总览 (品类行数: {len(overview.get('category_rows', []))}):")
        for row in overview.get("category_rows", [])[:3]:
            print(f"    {row}")

        # 3. 公司趋势 (returns List[Dict] directly, months param is int)
        trend = await v2_inventory_analysis_service.get_company_trend(db, project_id, 6)
        print(f"\n[3] 公司趋势 (数据点: {len(trend)}):")
        for pt in trend[:3]:
            print(f"    {pt}")

        # 4. 洞察
        insights = await v2_inventory_analysis_service.get_company_insights(db, project_id, "2025-03")
        print(f"\n[4] 公司洞察 (条目数: {len(insights.get('insights', []))}):")
        for ins in insights.get("insights", [])[:3]:
            print(f"    [{ins.get('level','')}] {ins.get('title','')}: {ins.get('detail','')}")

        # 5. 供应商总览 (returns Dict with "suppliers" key)
        supplier_ov = await v2_inventory_analysis_service.get_supplier_overview(db, project_id, "2025-03")
        supplier_list = supplier_ov.get("suppliers", []) if isinstance(supplier_ov, dict) else supplier_ov
        print(f"\n[5] 供应商总览 (行数: {len(supplier_list)}):")
        for row in supplier_list[:3]:
            print(f"    {row.get('supplier_name','')}: 余额={row.get('stock_balance',0)}, 库销比={row.get('inventory_sales_ratio','N/A')}")

        # 6. 供应商积压 (returns Dict with "backlog" key)
        backlog = await v2_inventory_analysis_service.get_supplier_backlog(db, project_id, "2025-03")
        backlog_list = backlog.get("backlog", []) if isinstance(backlog, dict) else backlog
        print(f"\n[6] 供应商积压TOP10 (行数: {len(backlog_list)}):")
        for row in backlog_list[:3]:
            print(f"    {row.get('supplier_name','')}: 库销比={row.get('inventory_sales_ratio','N/A')}")

        # 7. 供应商异常效期 (returns Dict with "abnormal_age" key)
        abnormal = await v2_inventory_analysis_service.get_supplier_abnormal_age(db, project_id, "2025-03")
        abnormal_list = abnormal.get("abnormal_age", []) if isinstance(abnormal, dict) else abnormal
        print(f"\n[7] 供应商异常效期TOP10 (行数: {len(abnormal_list)}):")
        for row in abnormal_list[:3]:
            print(f"    {row.get('supplier_name','')}: 过期={row.get('expired_amount',0)}, 近效期={row.get('near_expiry_amount',0)}")

        # 8. 采购员绩效 (returns Dict with "buyers" key)
        buyer = await v2_inventory_analysis_service.get_buyer_performance(db, project_id, "2025-03")
        buyer_list = buyer.get("buyers", []) if isinstance(buyer, dict) else buyer
        print(f"\n[8] 采购员绩效 (行数: {len(buyer_list)}):")
        for row in buyer_list:
            print(f"    {row.get('buyer_name','')}: 周转={row.get('turnover_score',0)}, 效期={row.get('expiry_score',0)}, 备货={row.get('stocking_score',0)}")

        # 9. SKU TOP
        sku = await v2_inventory_analysis_service.get_sku_tops(db, project_id, "2025-03")
        print(f"\n[9] SKU TOP分析:")
        print(f"    畅销TOP: {len(sku.get('best_selling', []))} 条")
        print(f"    滞销TOP: {len(sku.get('slow_moving', []))} 条")
        print(f"    近效期TOP: {len(sku.get('near_expiry', []))} 条")

        # 10. 期间对比 (returns Tuple[List[InventoryPeriodComparison], int])
        rows, total = await v2_inventory_analysis_service.get_period_comparison_list(
            db, project_id, "2025-03", page=1, page_size=5
        )
        print(f"\n[10] 期间对比 (总数: {total}):")
        for row in rows[:3]:
            # row is an ORM object, access attributes directly
            print(f"    {row.product_name}: 库存={row.closing_stock_financial}, 同比={row.yoy_stock_change}%")

    print("\n========== 验证完成 ==========")


async def main():
    print("=" * 60)
    print("  V2 库存分析 端到端测试")
    print("=" * 60)

    async with AsyncSessionCore() as db:
        project_id = await ensure_test_data(db)

    success = await run_v2_calculation(project_id)
    if success:
        await verify_v2_endpoints(project_id)

    print("\n[END] 端到端测试完成!")


if __name__ == "__main__":
    asyncio.run(main())
