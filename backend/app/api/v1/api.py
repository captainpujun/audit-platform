"""
智审慧计 - V1路由聚合
"""
from fastapi import APIRouter

from app.api.v1 import (
    auth,
    organization,
    audit_project,
    audit_material,
    audit_workpaper,
    audit_rectification,
    ai_analysis,
    inventory_analysis,
    inventory_analysis_v2,
    system,
    export,
    import_data,
    alert,
    report,
    dashboard,
)

api_router = APIRouter()

# 认证路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证管理"])

# 组织与人员权限模块
api_router.include_router(
    organization.router, prefix="/organization", tags=["组织与人员权限"]
)

# 审计项目全生命周期模块
api_router.include_router(
    audit_project.router, prefix="/audit-project", tags=["审计项目"]
)

# 审计资料归集模块
api_router.include_router(
    audit_material.router, prefix="/audit-material", tags=["审计资料"]
)

# 审计底稿管控模块
api_router.include_router(
    audit_workpaper.router, prefix="/audit-workpaper", tags=["审计底稿"]
)

# 审计错报整改台账模块
api_router.include_router(
    audit_rectification.router, prefix="/audit-rectification", tags=["错报整改"]
)

# AI分析接口
api_router.include_router(
    ai_analysis.router, prefix="/ai", tags=["AI分析"]
)

# 库存分析模块
api_router.include_router(
    inventory_analysis.router, prefix="/inventory-analysis", tags=["库存分析"]
)

# 库存分析V2模块（多期对比、供应商/采购员/SKU分析）
api_router.include_router(
    inventory_analysis_v2.router, prefix="/inventory-analysis-v2", tags=["库存分析V2"]
)

# 系统设置模块（字典管理、操作日志）
api_router.include_router(
    system.router, prefix="/system", tags=["系统设置"]
)

# 通用导出模块
api_router.include_router(
    export.router, prefix="/export", tags=["数据导出"]
)

# 数据导入模块
api_router.include_router(
    import_data.router, prefix="/import", tags=["数据导入"]
)

# 异常告警模块
api_router.include_router(
    alert.router, prefix="/alert", tags=["异常告警"]
)

# 报告生成模块
api_router.include_router(
    report.router, prefix="/report", tags=["报告生成"]
)

# 工作台聚合统计
api_router.include_router(
    dashboard.router, prefix="/dashboard", tags=["工作台"]
)
