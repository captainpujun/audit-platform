"""
智审慧计 - 异常告警 Service层
包含：规则管理、告警引擎、告警记录、站内通知
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import AlertRule, AlertRecord, AlertNotification
from app.schemas.alert import AlertRuleCreate, AlertRuleUpdate


# ==================== 条件运算符映射 ====================

OPERATOR_MAP = {
    "gt": lambda a, b: float(a) > float(b),
    "lt": lambda a, b: float(a) < float(b),
    "gte": lambda a, b: float(a) >= float(b),
    "lte": lambda a, b: float(a) <= float(b),
    "eq": lambda a, b: str(a) == str(b),
    "neq": lambda a, b: str(a) != str(b),
    "contains": lambda a, b: str(b) in str(a),
}

SEVERITY_LABELS = {1: "低", 2: "中", 3: "高", 4: "紧急"}


class AlertRuleService:
    """告警规则管理服务"""

    async def get_list(
        self,
        db: AsyncSession,
        firm_id: int,
        page: int = 1,
        page_size: int = 20,
        module: Optional[str] = None,
        enabled: Optional[int] = None,
    ) -> tuple[List[AlertRule], int]:
        """获取告警规则列表（分页）"""
        stmt = select(AlertRule).where(AlertRule.firm_id == firm_id)
        count_stmt = select(func.count(AlertRule.id)).where(AlertRule.firm_id == firm_id)

        if module:
            stmt = stmt.where(AlertRule.module == module)
            count_stmt = count_stmt.where(AlertRule.module == module)
        if enabled is not None:
            stmt = stmt.where(AlertRule.enabled == enabled)
            count_stmt = count_stmt.where(AlertRule.enabled == enabled)

        # 总数
        total_result = await db.execute(count_stmt)
        total = total_result.scalar() or 0

        # 分页
        stmt = stmt.order_by(AlertRule.id.desc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, rule_id: int) -> Optional[AlertRule]:
        """根据ID获取告警规则"""
        stmt = select(AlertRule).where(AlertRule.id == rule_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, data: AlertRuleCreate, created_by: Optional[int] = None) -> AlertRule:
        """创建告警规则"""
        rule = AlertRule(**data.model_dump(), created_by=created_by)
        db.add(rule)
        await db.flush()
        await db.refresh(rule)
        return rule

    async def update(self, db: AsyncSession, rule_id: int, data: AlertRuleUpdate) -> Optional[AlertRule]:
        """更新告警规则"""
        rule = await self.get_by_id(db, rule_id)
        if not rule:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(rule, field, value)
        await db.flush()
        await db.refresh(rule)
        return rule

    async def delete(self, db: AsyncSession, rule_id: int) -> bool:
        """删除告警规则"""
        rule = await self.get_by_id(db, rule_id)
        if not rule:
            return False
        await db.delete(rule)
        await db.flush()
        return True


class AlertEngine:
    """告警规则引擎 - 数据变更时自动检查并触发告警"""

    async def evaluate_rules(
        self, db: AsyncSession, firm_id: int, module: str, data_context: Dict[str, Any]
    ) -> List[AlertRecord]:
        """
        遍历该模块的已启用规则，逐条检查 data_context 是否满足条件。
        满足条件则生成告警记录 + 通知。

        Args:
            db: 数据库会话
            firm_id: 事务所ID
            module: 模块名 (inventory/workpaper/voucher/rectification)
            data_context: 数据上下文，如 {"turnover_days": 120, "stock_balance": 500000}

        Returns:
            触发的告警记录列表
        """
        # 查询该模块已启用的规则
        stmt = select(AlertRule).where(
            and_(AlertRule.firm_id == firm_id, AlertRule.module == module, AlertRule.enabled == 1)
        )
        result = await db.execute(stmt)
        rules = result.scalars().all()

        triggered = []
        for rule in rules:
            field_value = data_context.get(rule.condition_field)
            if field_value is None:
                continue

            op_func = OPERATOR_MAP.get(rule.condition_op)
            if not op_func:
                continue

            try:
                if op_func(field_value, rule.condition_value):
                    record = await self.trigger_alert(
                        db=db,
                        rule=rule,
                        title=f"[{SEVERITY_LABELS.get(rule.severity, '未知')}] {rule.name}",
                        content=(
                            f"规则「{rule.name}」触发告警\n"
                            f"模块: {module}\n"
                            f"条件: {rule.condition_field} {rule.condition_op} {rule.condition_value}\n"
                            f"实际值: {field_value}"
                        ),
                        source_module=module,
                    )
                    triggered.append(record)
            except (ValueError, TypeError):
                # 条件值无法转换为数值时跳过
                continue

        return triggered

    async def trigger_alert(
        self,
        db: AsyncSession,
        rule: AlertRule,
        title: str,
        content: str,
        source_module: Optional[str] = None,
        source_id: Optional[int] = None,
        project_id: Optional[int] = None,
    ) -> AlertRecord:
        """生成告警记录 + 站内通知"""
        # 创建告警记录
        record = AlertRecord(
            rule_id=rule.id,
            firm_id=rule.firm_id,
            project_id=project_id,
            severity=rule.severity,
            title=title,
            content=content,
            source_module=source_module,
            source_id=source_id,
            status=1,
        )
        db.add(record)
        await db.flush()
        await db.refresh(record)

        # 创建站内通知（通知规则创建者）
        if rule.created_by:
            notification = AlertNotification(
                alert_id=record.id,
                user_id=rule.created_by,
                is_read=0,
            )
            db.add(notification)
            await db.flush()

        return record


class AlertRecordService:
    """告警记录服务"""

    async def get_list(
        self,
        db: AsyncSession,
        firm_id: int,
        page: int = 1,
        page_size: int = 20,
        severity: Optional[int] = None,
        status: Optional[int] = None,
        project_id: Optional[int] = None,
    ) -> tuple[List[AlertRecord], int]:
        """获取告警记录列表（分页）"""
        stmt = select(AlertRecord).where(AlertRecord.firm_id == firm_id)
        count_stmt = select(func.count(AlertRecord.id)).where(AlertRecord.firm_id == firm_id)

        if severity is not None:
            stmt = stmt.where(AlertRecord.severity == severity)
            count_stmt = count_stmt.where(AlertRecord.severity == severity)
        if status is not None:
            stmt = stmt.where(AlertRecord.status == status)
            count_stmt = count_stmt.where(AlertRecord.status == status)
        if project_id is not None:
            stmt = stmt.where(AlertRecord.project_id == project_id)
            count_stmt = count_stmt.where(AlertRecord.project_id == project_id)

        total_result = await db.execute(count_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.order_by(AlertRecord.id.desc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, record_id: int) -> Optional[AlertRecord]:
        """获取告警记录详情"""
        stmt = select(AlertRecord).where(AlertRecord.id == record_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def acknowledge(self, db: AsyncSession, record_id: int, user_id: int) -> Optional[AlertRecord]:
        """确认告警"""
        record = await self.get_by_id(db, record_id)
        if not record:
            return None
        record.status = 2
        record.acknowledged_by = user_id
        record.acknowledged_at = datetime.now()
        await db.flush()
        await db.refresh(record)
        return record

    async def ignore(self, db: AsyncSession, record_id: int) -> Optional[AlertRecord]:
        """忽略告警"""
        record = await self.get_by_id(db, record_id)
        if not record:
            return None
        record.status = 3
        await db.flush()
        await db.refresh(record)
        return record

    async def get_statistics(self, db: AsyncSession, firm_id: int) -> Dict[str, Any]:
        """告警统计（按严重程度/模块分组）"""
        # 按严重程度统计
        severity_stmt = (
            select(AlertRecord.severity, func.count(AlertRecord.id))
            .where(AlertRecord.firm_id == firm_id)
            .group_by(AlertRecord.severity)
        )
        severity_result = await db.execute(severity_stmt)
        by_severity = {row[0]: row[1] for row in severity_result.all()}

        # 按状态统计
        status_stmt = (
            select(AlertRecord.status, func.count(AlertRecord.id))
            .where(AlertRecord.firm_id == firm_id)
            .group_by(AlertRecord.status)
        )
        status_result = await db.execute(status_stmt)
        by_status = {row[0]: row[1] for row in status_result.all()}

        # 按模块统计
        module_stmt = (
            select(AlertRecord.source_module, func.count(AlertRecord.id))
            .where(AlertRecord.firm_id == firm_id)
            .group_by(AlertRecord.source_module)
        )
        module_result = await db.execute(module_stmt)
        by_module = {row[0]: row[1] for row in module_result.all() if row[0]}

        # 总数
        total_stmt = select(func.count(AlertRecord.id)).where(AlertRecord.firm_id == firm_id)
        total_result = await db.execute(total_stmt)
        total = total_result.scalar() or 0

        # 未处理数
        pending_stmt = (
            select(func.count(AlertRecord.id))
            .where(AlertRecord.firm_id == firm_id, AlertRecord.status == 1)
        )
        pending_result = await db.execute(pending_stmt)
        pending = pending_result.scalar() or 0

        return {
            "total": total,
            "pending": pending,
            "by_severity": by_severity,
            "by_status": by_status,
            "by_module": by_module,
        }


class NotificationService:
    """站内通知服务"""

    async def get_list(
        self,
        db: AsyncSession,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        is_read: Optional[int] = None,
    ) -> tuple[List[AlertNotification], int]:
        """获取通知列表（分页）"""
        stmt = select(AlertNotification).where(AlertNotification.user_id == user_id)
        count_stmt = select(func.count(AlertNotification.id)).where(AlertNotification.user_id == user_id)

        if is_read is not None:
            stmt = stmt.where(AlertNotification.is_read == is_read)
            count_stmt = count_stmt.where(AlertNotification.is_read == is_read)

        total_result = await db.execute(count_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.order_by(AlertNotification.id.desc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_unread_count(self, db: AsyncSession, user_id: int) -> int:
        """获取未读通知数量"""
        stmt = (
            select(func.count(AlertNotification.id))
            .where(AlertNotification.user_id == user_id, AlertNotification.is_read == 0)
        )
        result = await db.execute(stmt)
        return result.scalar() or 0

    async def mark_read(self, db: AsyncSession, notification_id: int, user_id: int) -> Optional[AlertNotification]:
        """标记单条通知已读"""
        stmt = select(AlertNotification).where(
            AlertNotification.id == notification_id,
            AlertNotification.user_id == user_id,
        )
        result = await db.execute(stmt)
        notification = result.scalar_one_or_none()
        if not notification:
            return None
        notification.is_read = 1
        notification.read_at = datetime.now()
        await db.flush()
        await db.refresh(notification)
        return notification

    async def mark_all_read(self, db: AsyncSession, user_id: int) -> int:
        """标记所有通知为已读"""
        stmt = select(AlertNotification).where(
            AlertNotification.user_id == user_id,
            AlertNotification.is_read == 0,
        )
        result = await db.execute(stmt)
        notifications = result.scalars().all()
        count = 0
        for n in notifications:
            n.is_read = 1
            n.read_at = datetime.now()
            count += 1
        await db.flush()
        return count


# 全局单例
alert_rule_service = AlertRuleService()
alert_engine = AlertEngine()
alert_record_service = AlertRecordService()
notification_service = NotificationService()
