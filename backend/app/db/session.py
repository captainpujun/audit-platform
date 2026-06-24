"""
智审慧计 - 数据库会话管理
SQLAlchemy 2.0 异步ORM配置
"""
import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


# 创建异步引擎 - 基础业务库（connect_timeout=5 秒，避免无限阻塞）
engine_core = create_async_engine(
    settings.DB_CORE_URL,
    pool_size=settings.DB_CORE_POOL_SIZE,
    max_overflow=settings.DB_CORE_MAX_OVERFLOW,
    pool_pre_ping=True,
    echo=settings.DEBUG,
    connect_args={"connect_timeout": 5},
)

# 创建异步引擎 - AI附属库
engine_ai = create_async_engine(
    settings.DB_AI_URL,
    pool_size=settings.DB_AI_POOL_SIZE,
    max_overflow=settings.DB_AI_MAX_OVERFLOW,
    pool_pre_ping=True,
    echo=settings.DEBUG,
    connect_args={"connect_timeout": 5},
)

# 创建异步会话工厂 - 基础业务库
AsyncSessionCore = async_sessionmaker(
    engine_core,
    class_=AsyncSession,
    expire_on_commit=False,
)

# 创建异步会话工厂 - AI附属库
AsyncSessionAI = async_sessionmaker(
    engine_ai,
    class_=AsyncSession,
    expire_on_commit=False,
)


class BaseCore(DeclarativeBase):
    """基础业务库ORM基类"""
    pass


class BaseAI(DeclarativeBase):
    """AI附属库ORM基类"""
    pass


async def get_core_session() -> AsyncGenerator[AsyncSession, None]:
    """获取基础业务库会话"""
    async with AsyncSessionCore() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_ai_session() -> AsyncGenerator[AsyncSession, None]:
    """获取AI附属库会话"""
    async with AsyncSessionAI() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """初始化数据库连接，若数据库不可用则仅警告不崩溃"""
    from sqlalchemy import text
    for name, engine in [("core", engine_core), ("ai", engine_ai)]:
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            print(f"[DB] {name} 数据库连接成功")
        except Exception as e:
            print(f"[DB] 警告: {name} 数据库连接失败 ({e.__class__.__name__}), 服务将以无数据库模式启动")


async def close_db():
    """关闭数据库连接"""
    await engine_core.dispose()
    await engine_ai.dispose()
