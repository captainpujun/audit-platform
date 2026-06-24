"""
智审慧计 - 数据库初始化脚本
功能：创建数据库、建表、插入种子数据

使用方式：
  cd backend
  python scripts/init_db.py                # 完整初始化
  python scripts/init_db.py --tables-only  # 仅建表
  python scripts/init_db.py --seed-only    # 仅插入种子数据
  python scripts/init_db.py --drop-all     # ⚠️ 危险：删除所有表
"""
import sys
import os
import asyncio
import argparse
from datetime import datetime

# 将项目根目录加入 sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy import text, create_engine
from sqlalchemy.ext.asyncio import create_async_engine
from app.config import settings
from app.models.base import BaseModel
from app.db.session import BaseAI
# 导入所有模型（触发注册）
import app.models  # noqa: F401
from app.core.security import hash_password


# ==================== 数据库创建 ====================

def create_databases():
    """创建数据库（如不存在）"""
    # 使用同步引擎连接MySQL（不指定数据库）
    base_url = (
        f"mysql+pymysql://{settings.DB_CORE_USER}:{settings.DB_CORE_PASSWORD}"
        f"@{settings.DB_CORE_HOST}:{settings.DB_CORE_PORT}/?charset=utf8mb4"
    )
    engine = create_engine(base_url)

    with engine.connect() as conn:
        # 创建核心业务库
        conn.execute(text(
            f"CREATE DATABASE IF NOT EXISTS `{settings.DB_CORE_NAME}` "
            f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        ))
        print(f"✅ 数据库 {settings.DB_CORE_NAME} 已就绪")

        # 创建AI附属库
        conn.execute(text(
            f"CREATE DATABASE IF NOT EXISTS `{settings.DB_AI_NAME}` "
            f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        ))
        print(f"✅ 数据库 {settings.DB_AI_NAME} 已就绪")

        conn.commit()

    engine.dispose()


# ==================== 建表 ====================

async def create_tables():
    """创建所有表"""
    # 核心业务库表
    engine_core = create_async_engine(settings.DB_CORE_URL, echo=False)
    async with engine_core.begin() as conn:
        await conn.run_sync(BaseModel.metadata.create_all)
    await engine_core.dispose()
    print(f"✅ 核心业务库表创建完成（{len(BaseModel.metadata.tables)} 张表）")

    # 列出所有表
    for table_name in sorted(BaseModel.metadata.tables.keys()):
        print(f"   📋 {table_name}")

    # AI附属库表
    if BaseAI.metadata.tables:
        engine_ai = create_async_engine(settings.DB_AI_URL, echo=False)
        async with engine_ai.begin() as conn:
            await conn.run_sync(BaseAI.metadata.create_all)
        await engine_ai.dispose()
        print(f"✅ AI附属库表创建完成（{len(BaseAI.metadata.tables)} 张表）")
        for table_name in sorted(BaseAI.metadata.tables.keys()):
            print(f"   📋 {table_name}")


async def drop_tables():
    """删除所有表（危险操作）"""
    confirm = input("⚠️  确认删除所有表？输入 YES 继续: ")
    if confirm != "YES":
        print("❌ 操作已取消")
        return

    engine_core = create_async_engine(settings.DB_CORE_URL, echo=False)
    async with engine_core.begin() as conn:
        await conn.run_sync(BaseModel.metadata.drop_all)
    await engine_core.dispose()
    print("⚠️  所有表已删除")


# ==================== 种子数据 ====================

async def seed_data():
    """插入种子数据"""
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

    engine_core = create_async_engine(settings.DB_CORE_URL, echo=False)
    session_factory = async_sessionmaker(engine_core, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        try:
            # ==================== 1. 默认事务所 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM firm"))
            count = result.scalar()
            if count == 0:
                await session.execute(text("""
                    INSERT INTO firm (firm_name, firm_code, unified_credit_code, contact_phone, status, created_at, updated_at)
                    VALUES ('示例会计师事务所', 'DEMO_FIRM', '91110000MA0EXAMPLE', '400-800-8888', 1, NOW(), NOW())
                """))
                print("   ✅ 默认事务所已创建")

            # ==================== 2. 默认部门 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM department"))
            count = result.scalar()
            if count == 0:
                departments = [
                    (1, '合伙人办公室', 'DEPT_PARTNER', 1, None, 0),
                    (1, '审计一部', 'DEPT_AUDIT_1', 2, None, 1),
                    (1, '审计二部', 'DEPT_AUDIT_2', 2, None, 2),
                    (1, '质控部', 'DEPT_QC', 3, None, 3),
                    (1, '技术支持部', 'DEPT_TECH', 4, None, 4),
                    (1, '行政部', 'DEPT_ADMIN', 5, None, 5),
                ]
                for firm_id, name, code, dtype, parent, sort in departments:
                    await session.execute(text(
                        "INSERT INTO department (firm_id, dept_name, dept_code, dept_type, parent_id, sort_order, status, created_at, updated_at) "
                        "VALUES (:firm_id, :name, :code, :dtype, :parent, :sort, 1, NOW(), NOW())"
                    ), {"firm_id": firm_id, "name": name, "code": code, "dtype": dtype, "parent": parent, "sort": sort})
                print("   ✅ 默认部门已创建（6个）")

            # ==================== 3. 默认管理员账号 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM staff"))
            count = result.scalar()
            if count == 0:
                admin_pwd = hash_password(os.environ.get("ADMIN_DEFAULT_PASSWORD", "admin123456"))
                await session.execute(text("""
                    INSERT INTO staff (firm_id, employee_no, name, gender, phone, email, position, qualification_level, username, hashed_password, status, created_at, updated_at)
                    VALUES (1, 'EMP001', '系统管理员', 1, '13800138000', 'admin@example.com', '系统管理员', 5, 'admin', :pwd, 1, NOW(), NOW())
                """), {"pwd": admin_pwd})
                print("   ✅ 管理员账号已创建 (admin / 请查看 .env 中 ADMIN_DEFAULT_PASSWORD 配置)")

                # 普通审计员
                auditor_pwd = hash_password(os.environ.get("AUDITOR_DEFAULT_PASSWORD", "auditor123"))
                await session.execute(text("""
                    INSERT INTO staff (firm_id, employee_no, name, gender, phone, email, position, qualification_level, username, hashed_password, status, created_at, updated_at)
                    VALUES (1, 'EMP002', '张审计', 1, '13900139000', 'zhang@example.com', '项目经理', 3, 'auditor', :pwd, 1, NOW(), NOW())
                """), {"pwd": auditor_pwd})
                print("   ✅ 审计员账号已创建 (auditor / 请查看 .env 中 AUDITOR_DEFAULT_PASSWORD 配置)")

            # ==================== 4. 默认角色 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM role"))
            count = result.scalar()
            if count == 0:
                roles = [
                    (1, '超级管理员', 'ROLE_SUPER_ADMIN', 1, '系统超级管理员，拥有全部权限'),
                    (1, '合伙人', 'ROLE_PARTNER', 2, '项目合伙人，拥有项目审批和查看权限'),
                    (1, '项目经理', 'ROLE_MANAGER', 2, '项目经理，负责项目执行管理'),
                    (1, '审计员', 'ROLE_AUDITOR', 2, '普通审计员，负责底稿编制'),
                    (1, '质控人员', 'ROLE_QC', 2, '质控部人员，负责底稿复核'),
                ]
                for firm_id, name, code, rtype, desc in roles:
                    await session.execute(text(
                        "INSERT INTO role (firm_id, role_name, role_code, role_type, description, status, created_at, updated_at) "
                        "VALUES (:firm_id, :name, :code, :rtype, :desc, 1, NOW(), NOW())"
                    ), {"firm_id": firm_id, "name": name, "code": code, "rtype": rtype, "desc": desc})
                print("   ✅ 默认角色已创建（5个）")

            # ==================== 5. 默认权限 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM permission"))
            count = result.scalar()
            if count == 0:
                permissions = [
                    # 菜单权限
                    (None, '组织管理', 'org:view', 1, '/organization', 1),
                    (None, '审计项目', 'project:view', 1, '/audit-project', 2),
                    (None, '审计资料', 'material:view', 1, '/audit-material', 3),
                    (None, '审计底稿', 'workpaper:view', 1, '/audit-workpaper', 4),
                    (None, '错报整改', 'rectification:view', 1, '/audit-rectification', 5),
                    (None, 'AI分析', 'ai:view', 1, '/ai-analysis', 6),
                    (None, '系统设置', 'system:view', 1, '/system', 7),
                    # 按钮权限
                    (1, '新增部门', 'org:dept:create', 2, None, 1),
                    (1, '编辑部门', 'org:dept:edit', 2, None, 2),
                    (1, '删除部门', 'org:dept:delete', 2, None, 3),
                    (1, '新增人员', 'org:staff:create', 2, None, 4),
                    (1, '编辑人员', 'org:staff:edit', 2, None, 5),
                    (2, '创建项目', 'project:create', 2, None, 1),
                    (2, '编辑项目', 'project:edit', 2, None, 2),
                    (2, '删除项目', 'project:delete', 2, None, 3),
                    (2, '项目状态变更', 'project:status', 2, None, 4),
                    (4, '编制底稿', 'workpaper:create', 2, None, 1),
                    (4, '编辑底稿', 'workpaper:edit', 2, None, 2),
                    (4, '提交复核', 'workpaper:submit', 2, None, 3),
                    (4, '底稿复核', 'workpaper:review', 2, None, 4),
                    (6, 'AI分析', 'ai:analysis', 2, None, 1),
                    (6, 'AI配置', 'ai:config', 2, None, 2),
                    (6, 'AI日志', 'ai:log', 2, None, 3),
                ]
                for parent, name, code, ptype, url, sort in permissions:
                    parent_val = "NULL" if parent is None else str(parent)
                    url_val = "NULL" if url is None else f"'{url}'"
                    await session.execute(text(
                        f"INSERT INTO permission (parent_id, perm_name, perm_code, perm_type, resource_url, sort_order, status, created_at, updated_at) "
                        f"VALUES ({parent_val}, '{name}', '{code}', {ptype}, {url_val}, {sort}, 1, NOW(), NOW())"
                    ))
                print("   ✅ 默认权限已创建（23条）")

            # ==================== 6. 管理员角色关联 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM staff_role"))
            count = result.scalar()
            if count == 0:
                await session.execute(text("INSERT INTO staff_role (staff_id, role_id) VALUES (1, 1)"))
                await session.execute(text("INSERT INTO staff_role (staff_id, role_id) VALUES (2, 4)"))
                print("   ✅ 人员角色关联已建立")

            # ==================== 7. 默认底稿模板 ====================
            result = await session.execute(text("SELECT COUNT(*) FROM workpaper_template"))
            count = result.scalar()
            if count == 0:
                templates = [
                    (1, '货币资金审定表', 'WP_CASH', 'asset', '货币资金审计底稿模板', 1),
                    (1, '应收账款审定表', 'WP_AR', 'asset', '应收账款审计底稿模板', 2),
                    (1, '存货审定表', 'WP_INV', 'asset', '存货审计底稿模板', 3),
                    (1, '固定资产审定表', 'WP_FA', 'asset', '固定资产审计底稿模板', 4),
                    (1, '营业收入审定表', 'WP_REVENUE', 'income', '营业收入审计底稿模板', 5),
                    (1, '营业成本审定表', 'WP_COST', 'income', '营业成本审计底稿模板', 6),
                    (1, '管理费用审定表', 'WP_ADMIN_EXP', 'income', '管理费用审计底稿模板', 7),
                    (1, '总体审计策略', 'WP_STRATEGY', 'overall', '总体审计策略模板', 8),
                    (1, '风险评估工作底稿', 'WP_RISK', 'overall', '风险评估底稿模板', 9),
                    (1, '审计总结', 'WP_SUMMARY', 'overall', '审计总结底稿模板', 10),
                ]
                for firm_id, name, code, cat, desc, sort in templates:
                    await session.execute(text(
                        "INSERT INTO workpaper_template (firm_id, template_name, template_code, category, content_template, is_system, sort_order, status, created_at, updated_at) "
                        "VALUES (:firm_id, :name, :code, :cat, :desc, 1, :sort, 1, NOW(), NOW())"
                    ), {"firm_id": firm_id, "name": name, "code": code, "cat": cat, "desc": desc, "sort": sort})
                print("   ✅ 默认底稿模板已创建（10个）")

            await session.commit()
            print("\n🎉 种子数据初始化完成！")

        except Exception as e:
            await session.rollback()
            print(f"\n❌ 种子数据插入失败: {e}")
            raise
        finally:
            await engine_core.dispose()


# ==================== 主入口 ====================

async def main():
    parser = argparse.ArgumentParser(description="智审慧计数据库初始化")
    parser.add_argument("--tables-only", action="store_true", help="仅建表")
    parser.add_argument("--seed-only", action="store_true", help="仅插入种子数据")
    parser.add_argument("--drop-all", action="store_true", help="删除所有表")
    args = parser.parse_args()

    print("=" * 50)
    print("  智审慧计 - 数据库初始化")
    print("=" * 50)

    if args.drop_all:
        await drop_tables()
        return

    if not args.seed_only:
        print("\n📦 创建数据库...")
        create_databases()
        print("\n📋 创建表结构...")
        await create_tables()

    if not args.tables_only:
        print("\n🌱 插入种子数据...")
        await seed_data()

    print("\n" + "=" * 50)
    print("  ✅ 初始化完成！")
    print("=" * 50)
    print(f"\n  📌 后端地址: http://{settings.HOST}:{settings.PORT}")
    print(f"  📌 API文档:  http://{settings.HOST}:{settings.PORT}/api/docs")
    print(f"  📌 管理员:   admin / 请查看 .env 中 ADMIN_DEFAULT_PASSWORD")
    print()


if __name__ == "__main__":
    asyncio.run(main())
