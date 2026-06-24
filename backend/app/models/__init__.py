"""
智审慧计 - ORM模型统一注册
所有模型必须在此导入，确保 SQLAlchemy 能发现全部表定义
"""
from app.models.base import BaseModel, AIExtendModel, SoftDeleteModel

# ==================== 组织与人员权限 ====================
from app.models.organization import (
    Firm,
    Department,
    Staff,
    Role,
    Permission,
    staff_department_table,
    role_permission_table,
    staff_role_table,
)

# ==================== 审计项目 ====================
from app.models.audit_project import (
    Client,
    AuditProject,
    ProjectMember,
    RiskAssessment,
)

# ==================== 审计资料 ====================
from app.models.audit_material import (
    Ledger,
    Voucher,
    Attachment,
)

# ==================== 审计底稿 ====================
from app.models.audit_workpaper import (
    WorkpaperTemplate,
    Workpaper,
    WorkpaperVersion,
    WorkpaperReviewLog,
)

# ==================== 错报整改 ====================
from app.models.audit_rectification import (
    Misstatement,
    RectificationTracking,
)

# ==================== AI分析 ====================
from app.models.ai_analysis import (
    AITask,
    AIConversation,
    AIMessage,
    AIAnalysisResult,
    AILog,
)

# ==================== 异常告警 ====================
from app.models.alert import (
    AlertRule,
    AlertRecord,
    AlertNotification,
)

# ==================== 系统设置 ====================
from app.models.system import (
    SysDictType,
    SysDictData,
    SysOperationLog,
)

# ==================== 报告生成 ====================
from app.models.report import (
    ReportTemplate,
    GeneratedReport,
)

# ==================== 库存分析 ====================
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

__all__ = [
    # 基类
    "BaseModel",
    "AIExtendModel",
    "SoftDeleteModel",
    # 组织与人员
    "Firm",
    "Department",
    "Staff",
    "Role",
    "Permission",
    "staff_department_table",
    "role_permission_table",
    "staff_role_table",
    # 审计项目
    "Client",
    "AuditProject",
    "ProjectMember",
    "RiskAssessment",
    # 审计资料
    "Ledger",
    "Voucher",
    "Attachment",
    # 审计底稿
    "WorkpaperTemplate",
    "Workpaper",
    "WorkpaperVersion",
    "WorkpaperReviewLog",
    # 错报整改
    "Misstatement",
    "RectificationTracking",
    # AI分析
    "AITask",
    "AIConversation",
    "AIMessage",
    "AIAnalysisResult",
    "AILog",
    # 异常告警
    "AlertRule",
    "AlertRecord",
    "AlertNotification",
    # 系统设置
    "SysDictType",
    "SysDictData",
    "SysOperationLog",
    # 报告生成
    "ReportTemplate",
    "GeneratedReport",
    # 库存分析
    "InventoryProduct",
    "InventoryLedger",
    "InventoryExpiry",
    "InventoryAnalysisResult",
    "InventorySummary",
    "InventorySupplierSummary",
    "InventoryBuyerSummary",
    "InventoryPeriodComparison",
]
