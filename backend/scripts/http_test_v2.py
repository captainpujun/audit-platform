"""
HTTP级联调测试 — 验证V2库存分析所有端点
使用 httpx.AsyncClient + ASGITransport，不需要启动 uvicorn
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
from app.main import app
from app.core.security import create_access_token

PROJECT_ID = 1
PERIOD = "2025-03"
BASE = "/api/v1/inventory-analysis-v2"


async def get_auth_headers():
    token = create_access_token(data={"sub": "test_admin", "user_id": 1})
    return {"Authorization": f"Bearer {token}"}


def check_ok(resp):
    """统一判断：HTTP 200 且 code ∈ {0, 200}"""
    return resp.status_code == 200 and resp.json().get("code") in (0, 200)


async def main():
    headers = await get_auth_headers()
    passed = 0
    failed = 0

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
        headers=headers,
        timeout=30.0,
    ) as client:

        tests = [
            # (name, method, path, params, validator)
            (
                "POST /calculate", "POST", f"{BASE}/calculate",
                {"project_id": PROJECT_ID, "period": PERIOD, "periods_range": 6, "top_n": 10},
                lambda d: f"v1_result={bool(d.get('v1_result'))}, comp={d.get('period_comparison_count')}, supplier={d.get('supplier_summary_count')}, buyer={d.get('buyer_summary_count')}"
            ),
            (
                "GET /overview/kpi", "GET", f"{BASE}/overview/kpi",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"products={d.get('total_products')}, stock={d.get('total_closing_stock')}, sales={d.get('total_sales')}, turnover={d.get('avg_turnover_days')}d, yoy_stock={d.get('yoy_stock_change')}"
            ),
            (
                "GET /company/overview", "GET", f"{BASE}/company/overview",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"categories={len(d.get('category_rows', []))}, total_stock={d.get('total_stock')}, total_sales={d.get('total_sales')}"
            ),
            (
                "GET /company/trend", "GET", f"{BASE}/company/trend",
                {"project_id": PROJECT_ID, "months": 6},
                lambda d: f"points={len(d)}, periods={[t.get('period') for t in d]}"
            ),
            (
                "GET /company/insights", "GET", f"{BASE}/company/insights",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"insights={len(d.get('insights', []))}"
            ),
            (
                "GET /supplier/overview", "GET", f"{BASE}/supplier/overview",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"suppliers={len(d.get('suppliers', []))}"
            ),
            (
                "GET /supplier/backlog", "GET", f"{BASE}/supplier/backlog",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"backlog={len(d.get('backlog', []))}"
            ),
            (
                "GET /supplier/abnormal-age", "GET", f"{BASE}/supplier/abnormal-age",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"abnormal={len(d.get('abnormal_age', []))}"
            ),
            (
                "GET /supplier/hot-selling", "GET", f"{BASE}/supplier/hot-selling",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"hot_selling={len(d.get('hot_selling', []))}"
            ),
            (
                "GET /supplier/trend", "GET", f"{BASE}/supplier/trend",
                {"project_id": PROJECT_ID, "supplier_name": "伊利集团经销商", "months": 6},
                lambda d: f"trend_points={len(d)}"
            ),
            (
                "GET /buyer/performance", "GET", f"{BASE}/buyer/performance",
                {"project_id": PROJECT_ID, "period": PERIOD},
                lambda d: f"buyers={len(d.get('buyers', []))}, scores={[(b.get('buyer_name'), b.get('turnover_score'), b.get('expiry_score'), b.get('stocking_score')) for b in d.get('buyers', [])]}"
            ),
            (
                "GET /sku/tops", "GET", f"{BASE}/sku/tops",
                {"project_id": PROJECT_ID, "period": PERIOD, "top_n": 5},
                lambda d: f"keys={list(d.keys())}, counts={[(k, len(v)) for k, v in d.items()]}"
            ),
            (
                "GET /sku/trend", "GET", f"{BASE}/sku/trend",
                {"project_id": PROJECT_ID, "product_id": 1, "months": 6},
                lambda d: f"trend_points={len(d)}"
            ),
            (
                "GET /comparison/list", "GET", f"{BASE}/comparison/list",
                {"project_id": PROJECT_ID, "period": PERIOD, "page": 1, "page_size": 5},
                lambda d: f"items={len(d.get('data', [])) if isinstance(d, dict) else len(d)}, total={d.get('total', '?') if isinstance(d, dict) else '?'}"
            ),
        ]

        for i, (name, method, path, params, validator) in enumerate(tests, 1):
            print(f"\n[{i}/{len(tests)}] {name}")
            if method == "POST":
                resp = await client.post(path, params=params)
            else:
                resp = await client.get(path, params=params)

            data = resp.json()
            if check_ok(resp):
                detail = validator(data.get("data", data))
                print(f"  ✅ {detail}")
                passed += 1
            else:
                print(f"  ❌ status={resp.status_code}, code={data.get('code')}, msg={data.get('message')}")
                failed += 1

    print("\n" + "=" * 60)
    print(f"HTTP联调测试结果: {passed} passed / {failed} failed / {passed + failed} total")
    if failed == 0:
        print("🎉 全部14个V2端点测试通过！")
    else:
        print(f"⚠️ 有 {failed} 个端点失败")
    print("=" * 60)
    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
