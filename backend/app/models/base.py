"""
智审慧计 - 基础ORM模型
"""
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import BigInteger, DateTime, String, Text, DECIMAL, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import BaseCore


class BaseModel(BaseCore):
    """基础模型 - 所有业务表继承此类"""

    __abstract__ = True

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键ID")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间"
    )

    def to_dict(self) -> Dict[str, Any]:
        """将ORM对象转换为字典"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result


class AIExtendModel(BaseModel):
    """带AI扩展字段的基础模型"""

    __abstract__ = True

    ai_result: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="AI分析结果JSON")
    ai_risk_level: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="AI风险等级")
    ai_confidence: Mapped[Optional[float]] = mapped_column(DECIMAL(5, 4), nullable=True, comment="AI置信度")
    ai_analysis_log: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="AI分析日志JSON")


class SoftDeleteModel(AIExtendModel):
    """支持软删除的基础模型"""

    __abstract__ = True

    status: Mapped[int] = mapped_column(default=1, comment="状态: 1-正常 0-删除")
