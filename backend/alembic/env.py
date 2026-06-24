"""
中审比部 - Alembic 迁移环境
支持双数据库迁移：audit_core（基础业务库）+ audit_ai（AI附属库）

使用方式：
  # 核心库迁移
  alembic --x-arg db=core revision --autogenerate -m "描述"
  alembic --x-arg db=core upgrade head

  # AI库迁移
  alembic --x-arg db=ai revision --autogenerate -m "描述"
  alembic --x-arg db=ai upgrade head

  # 升级全部（先core后ai）
  alembic --x-arg db=core upgrade head && alembic --x-arg db=ai upgrade head
"""
import sys
import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# 将项目根目录加入 sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.config import settings

# Alembic Config对象
config = context.config

# 配置日志
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ==================== 双库元数据 ====================
# 导入所有模型以注册表定义
from app.models.base import BaseModel as CoreBase
# 导入全部模型（触发 __init__.py 注册）
import app.models  # noqa: F401

# AI库模型使用独立的DeclarativeBase
from app.db.session import BaseAI

# 为AI库模型创建元数据引用
# AI模型（AITask, AIConversation 等）继承自 BaseModel（CoreBase），
# 但需要写入 audit_ai 库。通过目标数据库参数区分处理。
target_core_metadata = CoreBase.metadata
target_ai_metadata = CoreBase.metadata  # AI模型也继承自CoreBase，运行时通过连接URL区分库


def get_target_db() -> str:
    """获取目标数据库标识"""
    x_arg = context.get_x_argument(as_dictionary=True)
    return x_arg.get("db", "core")


def get_url(db: str) -> str:
    """获取数据库连接URL"""
    if db == "ai":
        return settings.DB_AI_URL_SYNC
    return settings.DB_CORE_URL_SYNC


def include_object(object, name, type_, reflected, compare_to):
    """过滤对象：根据目标库决定迁移哪些表"""
    target_db = get_target_db()

    # AI库专属表
    ai_tables = {"ai_task", "ai_conversation", "ai_message", "ai_analysis_result", "ai_log"}

    if type_ == "table":
        if target_db == "ai":
            return name in ai_tables
        else:
            return name not in ai_tables

    return True


def run_migrations_offline() -> None:
    """离线模式迁移（生成SQL脚本）"""
    target_db = get_target_db()
    url = get_url(target_db)

    context.configure(
        url=url,
        target_metadata=target_core_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object,
        compare_type=True,
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """在线模式迁移（直接操作数据库）"""
    target_db = get_target_db()
    url = get_url(target_db)

    connectable = engine_from_config(
        {"sqlalchemy.url": url},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_core_metadata,
            include_object=include_object,
            compare_type=True,
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
