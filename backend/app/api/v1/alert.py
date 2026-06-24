"""
智审慧计 - 异常告警模块路由
包含：告警规则管理、告警记录查询、站内通知
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.schemas.alert import AlertRuleCreate, AlertRuleUpdate
from app.services.alert import (
    alert_rule_service,
    alert_record_service,
    notification_service,
    alert_engine,
)

router = APIRouter()


# ==================== 告警规则管理 ====================

@router.get("/rules", summary="告警规则列表")
async def list_alert_rules(
    module: Optional[str] = Query(None, description="关联模块"),
    enabled: Optional[int] = Query(None, description="启用状态"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取告警规则列表（分页）"""
    firm_id = current_user.get("firm_id", 1)
    rules, total = await alert_rule_service.get_list(
        db, firm_id=firm_id, page=page, page_size=page_size,
        module=module, enabled=enabled,
    )
    return page_response(
        data=[r.to_dict() for r in rules],
        total=total, page=page, page_size=page_size,
    )


@router.get("/rules/{rule_id}", summary="告警规则详情")
async def get_alert_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取告警规则详情"""
    rule = await alert_rule_service.get_by_id(db, rule_id)
    if not rule:
        raise AuditException(message="告警规则不存在", code=404)
    return success_response(data=rule.to_dict())


@router.post("/rules", summary="创建告警规则")
async def create_alert_rule(
    data: AlertRuleCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["alert:rule:manage"])),
):
    """创建告警规则"""
    created_by = current_user.get("id") or current_user.get("user_id")
    rule = await alert_rule_service.create(db, data, created_by=created_by)
    return success_response(data=rule.to_dict(), message="告警规则创建成功")


@router.put("/rules/{rule_id}", summary="更新告警规则")
async def update_alert_rule(
    rule_id: int,
    data: AlertRuleUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["alert:rule:manage"])),
):
    """更新告警规则"""
    rule = await alert_rule_service.update(db, rule_id, data)
    if not rule:
        raise AuditException(message="告警规则不存在", code=404)
    return success_response(data=rule.to_dict(), message="告警规则更新成功")


@router.delete("/rules/{rule_id}", summary="删除告警规则")
async def delete_alert_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["alert:rule:manage"])),
):
    """删除告警规则"""
    success = await alert_rule_service.delete(db, rule_id)
    if not success:
        raise AuditException(message="告警规则不存在", code=404)
    return success_response(message="告警规则删除成功")


@router.post("/rules/{rule_id}/test", summary="测试告警规则")
async def test_alert_rule(
    rule_id: int,
    test_data: dict,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """
    测试告警规则：使用提供的测试数据评估规则是否触发。
    请求体: {"turnover_days": 120, "stock_balance": 500000}
    """
    rule = await alert_rule_service.get_by_id(db, rule_id)
    if not rule:
        raise AuditException(message="告警规则不存在", code=404)

    from app.services.alert import OPERATOR_MAP, SEVERITY_LABELS
    field_value = test_data.get(rule.condition_field)
    if field_value is None:
        return success_response(data={
            "triggered": False,
            "message": f"测试数据中缺少字段: {rule.condition_field}",
        })

    op_func = OPERATOR_MAP.get(rule.condition_op)
    if not op_func:
        raise AuditException(message=f"不支持的运算符: {rule.condition_op}", code=400)

    try:
        triggered = op_func(field_value, rule.condition_value)
    except (ValueError, TypeError) as e:
        return success_response(data={
            "triggered": False,
            "message": f"条件值类型错误: {e}",
        })

    return success_response(data={
        "triggered": triggered,
        "field": rule.condition_field,
        "operator": rule.condition_op,
        "threshold": rule.condition_value,
        "actual_value": field_value,
        "severity": SEVERITY_LABELS.get(rule.severity, "未知"),
        "message": "条件满足，将触发告警" if triggered else "条件不满足，不会触发告警",
    })


# ==================== 告警记录 ====================

@router.get("/records", summary="告警记录列表")
async def list_alert_records(
    severity: Optional[int] = Query(None, description="严重程度"),
    status: Optional[int] = Query(None, description="状态"),
    project_id: Optional[int] = Query(None, description="项目ID"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取告警记录列表（分页）"""
    firm_id = current_user.get("firm_id", 1)
    records, total = await alert_record_service.get_list(
        db, firm_id=firm_id, page=page, page_size=page_size,
        severity=severity, status=status, project_id=project_id,
    )
    return page_response(
        data=[r.to_dict() for r in records],
        total=total, page=page, page_size=page_size,
    )


@router.get("/records/{record_id}", summary="告警记录详情")
async def get_alert_record(
    record_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取告警记录详情"""
    record = await alert_record_service.get_by_id(db, record_id)
    if not record:
        raise AuditException(message="告警记录不存在", code=404)
    return success_response(data=record.to_dict())


@router.post("/records/{record_id}/acknowledge", summary="确认告警")
async def acknowledge_alert(
    record_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """确认告警"""
    user_id = current_user.get("id") or current_user.get("user_id")
    record = await alert_record_service.acknowledge(db, record_id, user_id)
    if not record:
        raise AuditException(message="告警记录不存在", code=404)
    return success_response(data=record.to_dict(), message="告警已确认")


@router.post("/records/{record_id}/ignore", summary="忽略告警")
async def ignore_alert(
    record_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """忽略告警"""
    record = await alert_record_service.ignore(db, record_id)
    if not record:
        raise AuditException(message="告警记录不存在", code=404)
    return success_response(data=record.to_dict(), message="告警已忽略")


@router.get("/statistics", summary="告警统计")
async def get_alert_statistics(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取告警统计（按严重程度/模块/状态分组）"""
    firm_id = current_user.get("firm_id", 1)
    stats = await alert_record_service.get_statistics(db, firm_id=firm_id)
    return success_response(data=stats)


# ==================== 站内通知 ====================

@router.get("/notifications", summary="通知列表")
async def list_notifications(
    is_read: Optional[int] = Query(None, description="已读状态"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取当前用户的通知列表"""
    user_id = current_user.get("id") or current_user.get("user_id")
    notifications, total = await notification_service.get_list(
        db, user_id=user_id, page=page, page_size=page_size, is_read=is_read,
    )
    return page_response(
        data=[n.to_dict() for n in notifications],
        total=total, page=page, page_size=page_size,
    )


@router.get("/notifications/unread-count", summary="未读通知数量")
async def get_unread_count(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取当前用户的未读通知数量"""
    user_id = current_user.get("id") or current_user.get("user_id")
    count = await notification_service.get_unread_count(db, user_id=user_id)
    return success_response(data={"unread_count": count})


@router.put("/notifications/{notification_id}/read", summary="标记通知已读")
async def mark_notification_read(
    notification_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """标记单条通知为已读"""
    user_id = current_user.get("id") or current_user.get("user_id")
    notification = await notification_service.mark_read(db, notification_id, user_id)
    if not notification:
        raise AuditException(message="通知不存在", code=404)
    return success_response(data=notification.to_dict(), message="已标记为已读")


@router.put("/notifications/read-all", summary="全部标记已读")
async def mark_all_notifications_read(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """将当前用户的所有未读通知标记为已读"""
    user_id = current_user.get("id") or current_user.get("user_id")
    count = await notification_service.mark_all_read(db, user_id=user_id)
    return success_response(data={"marked_count": count}, message=f"已标记 {count} 条通知为已读")
