"""
初始化内置报告模板
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import engine_core
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

TEMPLATES = [
    {
        "firm_id": 1,
        "name": "审计发现报告",
        "type": "audit_finding",
        "description": "标准审计发现报告模板，包含发现摘要、风险分析和整改建议",
        "is_builtin": 1,
        "content_template": """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { font-family: "Microsoft YaHei", sans-serif; max-width: 900px; margin: 0 auto; padding: 40px; color: #333; }
  h1 { color: #1a5276; border-bottom: 3px solid #1a5276; padding-bottom: 10px; }
  h2 { color: #2e86c1; margin-top: 30px; }
  .meta { background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 20px 0; }
  .meta span { margin-right: 30px; }
  .finding { background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 15px 0; border-radius: 4px; }
  .finding.high { border-left-color: #dc3545; background: #f8d7da; }
  .finding.medium { border-left-color: #fd7e14; background: #fff3cd; }
  .finding.low { border-left-color: #28a745; background: #d4edda; }
  .summary { background: #e8f4f8; padding: 20px; border-radius: 8px; margin: 20px 0; }
  table { width: 100%; border-collapse: collapse; margin: 15px 0; }
  th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
  th { background: #1a5276; color: white; }
  tr:nth-child(even) { background: #f2f2f2; }
  .footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; }
</style>
</head>
<body>
<h1>{{title}}</h1>
<div class="meta">
  <span>项目名称：{{project_name}}</span>
  <span>客户名称：{{client_name}}</span>
  <span>审计期间：{{audit_period}}</span>
</div>

<h2>一、发现概要</h2>
<div class="summary">
  <p>本次审计共发现 <strong>{{findings_count}}</strong> 项问题，整体风险等级：<strong>{{risk_level}}</strong></p>
</div>

<h2>二、审计发现明细</h2>
{{findings_list}}

<h2>三、审计建议</h2>
{{recommendations}}

<h2>四、AI智能分析摘要</h2>
<div class="summary">
{{ai_summary}}
</div>

<div class="footer">
  <p>报告生成日期：{{generated_date}} | 智审慧计智能审计平台</p>
</div>
</body>
</html>"""
    },
    {
        "firm_id": 1,
        "name": "风险评估报告",
        "type": "risk_assessment",
        "description": "项目风险评估报告，包含风险评分、风险因素分析和控制措施建议",
        "is_builtin": 1,
        "content_template": """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { font-family: "Microsoft YaHei", sans-serif; max-width: 900px; margin: 0 auto; padding: 40px; color: #333; }
  h1 { color: #6c3483; border-bottom: 3px solid #6c3483; padding-bottom: 10px; }
  h2 { color: #8e44ad; margin-top: 30px; }
  .score-box { text-align: center; padding: 30px; margin: 20px 0; border-radius: 12px; }
  .score-box.high { background: linear-gradient(135deg, #e74c3c, #c0392b); color: white; }
  .score-box.medium { background: linear-gradient(135deg, #f39c12, #e67e22); color: white; }
  .score-box.low { background: linear-gradient(135deg, #27ae60, #229954); color: white; }
  .score-number { font-size: 48px; font-weight: bold; }
  .risk-item { padding: 12px; margin: 8px 0; border-radius: 6px; background: #f8f9fa; }
  .control { background: #e8f8f5; border-left: 4px solid #1abc9c; padding: 15px; margin: 10px 0; border-radius: 4px; }
  .summary { background: #f4ecf7; padding: 20px; border-radius: 8px; margin: 20px 0; }
  .footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; }
</style>
</head>
<body>
<h1>{{title}}</h1>

<div class="score-box {{risk_level}}">
  <div class="score-number">{{risk_score}}</div>
  <div>风险评分 | 等级：{{risk_level}}</div>
</div>

<h2>一、项目信息</h2>
<p>项目名称：{{project_name}}</p>

<h2>二、风险因素分析</h2>
{{risk_factors}}

<h2>三、控制措施建议</h2>
{{control_measures}}

<h2>四、AI智能分析</h2>
<div class="summary">
{{ai_summary}}
</div>

<div class="footer">
  <p>报告生成日期：{{generated_date}} | 智审慧计智能审计平台</p>
</div>
</body>
</html>"""
    },
    {
        "firm_id": 1,
        "name": "库存月度分析报告",
        "type": "inventory_monthly",
        "description": "库存月度分析报告，包含库存周转、效期预警、供应商分析等",
        "is_builtin": 1,
        "content_template": """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { font-family: "Microsoft YaHei", sans-serif; max-width: 900px; margin: 0 auto; padding: 40px; color: #333; }
  h1 { color: #0e6655; border-bottom: 3px solid #0e6655; padding-bottom: 10px; }
  h2 { color: #148f77; margin-top: 30px; }
  .kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 20px 0; }
  .kpi { background: #e8f8f5; padding: 20px; border-radius: 8px; text-align: center; }
  .kpi .value { font-size: 28px; font-weight: bold; color: #0e6655; }
  .kpi .label { color: #666; margin-top: 5px; }
  .warning { background: #fdedec; border-left: 4px solid #e74c3c; padding: 15px; margin: 10px 0; border-radius: 4px; }
  table { width: 100%; border-collapse: collapse; margin: 15px 0; }
  th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
  th { background: #0e6655; color: white; }
  tr:nth-child(even) { background: #f2f2f2; }
  .summary { background: #e8f8f5; padding: 20px; border-radius: 8px; margin: 20px 0; }
  .footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; }
</style>
</head>
<body>
<h1>{{title}}</h1>
<p>分析期间：{{period}} | 公司：{{company_name}}</p>

<div class="kpi-grid">
  <div class="kpi">
    <div class="value">{{total_stock_balance}}</div>
    <div class="label">库存余额合计</div>
  </div>
  <div class="kpi">
    <div class="value">{{total_sales}}</div>
    <div class="label">销售总额</div>
  </div>
  <div class="kpi">
    <div class="value">{{turnover_days}} 天</div>
    <div class="label">平均周转天数</div>
  </div>
</div>

<h2>一、效期预警</h2>
<div class="warning">
  过期金额：<strong>{{expired_amount}}</strong> | 近效期金额：<strong>{{near_expiry_amount}}</strong>
</div>

<h2>二、品类分布</h2>
{{category_distribution}}

<h2>三、供应商TOP10</h2>
{{supplier_top10}}

<h2>四、采购员业绩</h2>
{{buyer_performance}}

<h2>五、AI智能分析</h2>
<div class="summary">
{{ai_summary}}
</div>

<div class="footer">
  <p>报告生成日期：{{generated_date}} | 智审慧计智能审计平台</p>
</div>
</body>
</html>"""
    },
    {
        "firm_id": 1,
        "name": "审计工作总结报告",
        "type": "custom",
        "description": "通用审计工作总结报告模板",
        "is_builtin": 1,
        "content_template": """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { font-family: "Microsoft YaHei", sans-serif; max-width: 900px; margin: 0 auto; padding: 40px; color: #333; line-height: 1.8; }
  h1 { color: #1b2631; border-bottom: 3px solid #2c3e50; padding-bottom: 10px; text-align: center; }
  h2 { color: #2c3e50; margin-top: 30px; border-left: 4px solid #3498db; padding-left: 12px; }
  .meta { background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .section { margin: 20px 0; padding: 20px; background: #fafafa; border-radius: 8px; }
  table { width: 100%; border-collapse: collapse; margin: 15px 0; }
  th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
  th { background: #2c3e50; color: white; }
  .signature { margin-top: 60px; display: flex; justify-content: space-between; }
  .signature div { text-align: center; }
  .footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; text-align: center; }
</style>
</head>
<body>
<h1>{{title}}</h1>

<div class="meta">
  <span>项目名称：{{project_name}}</span>
  <span>客户名称：{{client_name}}</span>
  <span>审计期间：{{audit_period}}</span>
  <span>编制日期：{{generated_date}}</span>
</div>

<h2>一、审计目标与范围</h2>
<div class="section">
{{audit_scope}}
</div>

<h2>二、审计程序执行情况</h2>
<div class="section">
{{audit_procedures}}
</div>

<h2>三、审计发现</h2>
<div class="section">
{{findings_summary}}
</div>

<h2>四、审计结论</h2>
<div class="section">
{{conclusions}}
</div>

<h2>五、管理建议</h2>
<div class="section">
{{recommendations}}
</div>

<div class="signature">
  <div>编制人：____________<br>日期：____________</div>
  <div>复核人：____________<br>日期：____________</div>
  <div>项目负责人：____________<br>日期：____________</div>
</div>

<div class="footer">
  <p>智审慧计智能审计平台 | 本报告仅供内部使用</p>
</div>
</body>
</html>"""
    },
]


async def seed_templates():
    async with AsyncSession(engine_core) as session:
        for tpl in TEMPLATES:
            # Check if already exists
            result = await session.execute(
                text("SELECT id FROM report_template WHERE name = :name AND firm_id = :firm_id"),
                {"name": tpl["name"], "firm_id": tpl["firm_id"]}
            )
            if result.scalar():
                print(f"  [SKIP] {tpl['name']} already exists")
                continue

            await session.execute(
                text("""
                    INSERT INTO report_template (firm_id, name, type, description, content_template, is_builtin, status, created_at, updated_at)
                    VALUES (:firm_id, :name, :type, :description, :content_template, :is_builtin, :status, NOW(), NOW())
                """),
                {**tpl, "status": 1}
            )
            print(f"  [OK] Created: {tpl['name']}")

        await session.commit()
        print("\nDone!")


if __name__ == "__main__":
    asyncio.run(seed_templates())
