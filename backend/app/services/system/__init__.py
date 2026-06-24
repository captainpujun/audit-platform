"""
智审慧计 - 系统设置 Service层
"""
from typing import Optional, List, Dict, Any
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system import SysDictType, SysDictData, SysOperationLog
from app.schemas.system import (
    DictTypeCreate, DictTypeUpdate,
    DictDataCreate, DictDataUpdate,
)


class DictTypeService:
    """字典类型服务"""

    async def get_list(
        self, db: AsyncSession, keyword: Optional[str] = None, status: Optional[int] = None
    ) -> List[SysDictType]:
        """获取字典类型列表"""
        stmt = select(SysDictType)
        if keyword:
            stmt = stmt.where(
                (SysDictType.dict_name.contains(keyword)) | (SysDictType.dict_code.contains(keyword))
            )
        if status is not None:
            stmt = stmt.where(SysDictType.status == status)
        stmt = stmt.order_by(SysDictType.id)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, db: AsyncSession, dict_type_id: int) -> Optional[SysDictType]:
        """根据ID获取字典类型"""
        stmt = select(SysDictType).where(SysDictType.id == dict_type_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_code(self, db: AsyncSession, dict_code: str) -> Optional[SysDictType]:
        """根据编码获取字典类型"""
        stmt = select(SysDictType).where(SysDictType.dict_code == dict_code)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, data: DictTypeCreate) -> SysDictType:
        """创建字典类型"""
        # 检查编码唯一性
        existing = await self.get_by_code(db, data.dict_code)
        if existing:
            raise ValueError(f"字典编码 '{data.dict_code}' 已存在")
        dict_type = SysDictType(**data.model_dump())
        db.add(dict_type)
        await db.flush()
        await db.refresh(dict_type)
        return dict_type

    async def update(self, db: AsyncSession, dict_type_id: int, data: DictTypeUpdate) -> Optional[SysDictType]:
        """更新字典类型"""
        dict_type = await self.get_by_id(db, dict_type_id)
        if not dict_type:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(dict_type, field, value)
        await db.flush()
        await db.refresh(dict_type)
        return dict_type

    async def delete(self, db: AsyncSession, dict_type_id: int) -> bool:
        """删除字典类型（同时删除关联的字典数据）"""
        dict_type = await self.get_by_id(db, dict_type_id)
        if not dict_type:
            return False
        # 删除关联的字典数据
        data_stmt = select(SysDictData).where(SysDictData.dict_code == dict_type.dict_code)
        data_result = await db.execute(data_stmt)
        for item in data_result.scalars().all():
            await db.delete(item)
        # 删除字典类型
        await db.delete(dict_type)
        await db.flush()
        return True


class DictDataService:
    """字典数据服务"""

    async def get_list(
        self, db: AsyncSession, dict_code: str, status: Optional[int] = None
    ) -> List[SysDictData]:
        """根据字典编码获取字典数据列表"""
        stmt = select(SysDictData).where(SysDictData.dict_code == dict_code)
        if status is not None:
            stmt = stmt.where(SysDictData.status == status)
        stmt = stmt.order_by(SysDictData.sort_order, SysDictData.id)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, db: AsyncSession, data_id: int) -> Optional[SysDictData]:
        """根据ID获取字典数据"""
        stmt = select(SysDictData).where(SysDictData.id == data_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, data: DictDataCreate) -> SysDictData:
        """创建字典数据"""
        dict_data = SysDictData(**data.model_dump())
        db.add(dict_data)
        await db.flush()
        await db.refresh(dict_data)
        return dict_data

    async def update(self, db: AsyncSession, data_id: int, data: DictDataUpdate) -> Optional[SysDictData]:
        """更新字典数据"""
        dict_data = await self.get_by_id(db, data_id)
        if not dict_data:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(dict_data, field, value)
        await db.flush()
        await db.refresh(dict_data)
        return dict_data

    async def delete(self, db: AsyncSession, data_id: int) -> bool:
        """删除字典数据"""
        dict_data = await self.get_by_id(db, data_id)
        if not dict_data:
            return False
        await db.delete(dict_data)
        await db.flush()
        return True


class OperationLogService:
    """操作日志服务"""

    async def get_list(
        self,
        db: AsyncSession,
        operator: Optional[str] = None,
        op_type: Optional[str] = None,
        module: Optional[str] = None,
        date_start: Optional[str] = None,
        date_end: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[List[SysOperationLog], int]:
        """获取操作日志列表（分页）"""
        stmt = select(SysOperationLog)
        count_stmt = select(func.count(SysOperationLog.id))

        # 筛选条件
        if operator:
            stmt = stmt.where(SysOperationLog.operator.contains(operator))
            count_stmt = count_stmt.where(SysOperationLog.operator.contains(operator))
        if op_type:
            stmt = stmt.where(SysOperationLog.op_type == op_type)
            count_stmt = count_stmt.where(SysOperationLog.op_type == op_type)
        if module:
            stmt = stmt.where(SysOperationLog.module.contains(module))
            count_stmt = count_stmt.where(SysOperationLog.module.contains(module))
        if date_start:
            stmt = stmt.where(SysOperationLog.created_at >= date_start)
            count_stmt = count_stmt.where(SysOperationLog.created_at >= date_start)
        if date_end:
            stmt = stmt.where(SysOperationLog.created_at <= date_end)
            count_stmt = count_stmt.where(SysOperationLog.created_at <= date_end)

        # 总数
        total_result = await db.execute(count_stmt)
        total = total_result.scalar() or 0

        # 分页
        stmt = stmt.order_by(SysOperationLog.id.desc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, log_id: int) -> Optional[SysOperationLog]:
        """根据ID获取日志详情"""
        stmt = select(SysOperationLog).where(SysOperationLog.id == log_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        db: AsyncSession,
        operator: str,
        op_type: str,
        module: str,
        description: str,
        operator_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        request_method: Optional[str] = None,
        request_url: Optional[str] = None,
        request_body: Optional[str] = None,
        response_code: Optional[int] = None,
        user_agent: Optional[str] = None,
    ) -> SysOperationLog:
        """记录操作日志"""
        log = SysOperationLog(
            operator=operator,
            operator_id=operator_id,
            op_type=op_type,
            module=module,
            description=description,
            ip_address=ip_address,
            request_method=request_method,
            request_url=request_url,
            request_body=request_body,
            response_code=response_code,
            user_agent=user_agent,
        )
        db.add(log)
        await db.flush()
        await db.refresh(log)
        return log

    async def delete_before(self, db: AsyncSession, date_str: str) -> int:
        """删除指定日期之前的日志（用于日志清理）"""
        stmt = select(SysOperationLog).where(SysOperationLog.created_at < date_str)
        result = await db.execute(stmt)
        logs = result.scalars().all()
        count = 0
        for log in logs:
            await db.delete(log)
            count += 1
        await db.flush()
        return count
