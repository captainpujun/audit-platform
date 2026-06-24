"""
智审慧计 - CRUD基础操作类
提供通用的增删改查操作
"""
from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import BaseCore

ModelType = TypeVar("ModelType", bound=BaseCore)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """CRUD基础操作类"""

    def __init__(self, model: Type[ModelType]):
        """
        初始化CRUD对象
        :param model: SQLAlchemy模型类
        """
        self.model = model

    async def get(self, db: AsyncSession, id: Any) -> Optional[ModelType]:
        """根据ID获取单条记录"""
        stmt = select(self.model).where(self.model.id == id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        filters: Optional[Dict[str, Any]] = None,
        order_by: Optional[str] = None,
    ) -> tuple[List[ModelType], int]:
        """获取多条记录(分页)"""
        stmt = select(self.model)

        # 应用过滤条件
        if filters:
            for key, value in filters.items():
                if value is not None and hasattr(self.model, key):
                    stmt = stmt.where(getattr(self.model, key) == value)

        # 获取总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total = total_result.scalar()

        # 排序
        if order_by:
            if order_by.startswith("-"):
                stmt = stmt.order_by(getattr(self.model, order_by[1:]).desc())
            else:
                stmt = stmt.order_by(getattr(self.model, order_by).asc())
        else:
            stmt = stmt.order_by(self.model.id.desc())

        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        """创建记录"""
        obj_data = obj_in.model_dump()
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]],
    ) -> ModelType:
        """更新记录"""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def remove(self, db: AsyncSession, *, id: int) -> Optional[ModelType]:
        """删除记录(软删除)"""
        obj = await self.get(db, id)
        if obj:
            if hasattr(obj, "status"):
                obj.status = 0
                await db.flush()
            else:
                await db.delete(obj)
                await db.flush()
        return obj

    async def hard_remove(self, db: AsyncSession, *, id: int) -> bool:
        """硬删除记录"""
        stmt = delete(self.model).where(self.model.id == id)
        result = await db.execute(stmt)
        return result.rowcount > 0

    async def count(
        self,
        db: AsyncSession,
        filters: Optional[Dict[str, Any]] = None,
    ) -> int:
        """统计记录数"""
        stmt = select(func.count()).select_from(self.model)
        if filters:
            for key, value in filters.items():
                if value is not None and hasattr(self.model, key):
                    stmt = stmt.where(getattr(self.model, key) == value)
        result = await db.execute(stmt)
        return result.scalar()

    async def exists(self, db: AsyncSession, id: int) -> bool:
        """检查记录是否存在"""
        stmt = select(func.count()).select_from(self.model).where(self.model.id == id)
        result = await db.execute(stmt)
        return result.scalar() > 0

    async def get_by_field(
        self,
        db: AsyncSession,
        field_name: str,
        field_value: Any,
    ) -> Optional[ModelType]:
        """根据字段获取单条记录"""
        stmt = select(self.model).where(getattr(self.model, field_name) == field_value)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi_by_field(
        self,
        db: AsyncSession,
        field_name: str,
        field_value: Any,
    ) -> List[ModelType]:
        """根据字段获取多条记录"""
        stmt = select(self.model).where(getattr(self.model, field_name) == field_value)
        result = await db.execute(stmt)
        return result.scalars().all()
