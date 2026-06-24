"""
智审慧计 - 组织与人员权限 Service层
"""
from typing import Optional, List, Dict, Any
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.organization import Department, Staff, Role, Permission, staff_department_table, staff_role_table, role_permission_table
from app.schemas.organization import (
    DepartmentCreate, DepartmentUpdate,
    StaffCreate, StaffUpdate,
    RoleCreate, RoleUpdate
)
from app.core.security import hash_password


class DepartmentService:
    """部门服务"""

    async def get_tree(self, db: AsyncSession, firm_id: int) -> List[Department]:
        """获取部门树形结构"""
        stmt = (
            select(Department)
            .where(Department.firm_id == firm_id, Department.status == 1)
            .order_by(Department.sort_order, Department.id)
        )
        result = await db.execute(stmt)
        departments = result.scalars().all()
        return self._build_tree(departments, parent_id=None)

    async def get_by_id(self, db: AsyncSession, dept_id: int) -> Optional[Department]:
        """根据ID获取部门"""
        stmt = select(Department).where(Department.id == dept_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: DepartmentCreate) -> Department:
        """创建部门"""
        dept = Department(firm_id=firm_id, **data.model_dump())
        db.add(dept)
        await db.flush()
        await db.refresh(dept)
        return dept

    async def update(self, db: AsyncSession, dept_id: int, data: DepartmentUpdate) -> Optional[Department]:
        """更新部门"""
        dept = await self.get_by_id(db, dept_id)
        if not dept:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(dept, field, value)
        await db.flush()
        await db.refresh(dept)
        return dept

    async def delete(self, db: AsyncSession, dept_id: int) -> bool:
        """删除部门（软删除）"""
        dept = await self.get_by_id(db, dept_id)
        if not dept:
            return False
        dept.status = 0
        await db.flush()
        return True

    async def get_department_staff(self, db: AsyncSession, dept_id: int) -> List[Staff]:
        """获取部门下的人员"""
        stmt = (
            select(Staff)
            .join(staff_department_table)
            .where(staff_department_table.c.department_id == dept_id, Staff.status == 1)
            .order_by(Staff.employee_no)
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    def _build_tree(self, departments: List[Department], parent_id: Optional[int]) -> List[Dict]:
        """构建树形结构"""
        tree = []
        for dept in departments:
            if dept.parent_id == parent_id:
                node = {
                    "id": dept.id,
                    "dept_name": dept.dept_name,
                    "dept_code": dept.dept_code,
                    "dept_type": dept.dept_type,
                    "parent_id": dept.parent_id,
                    "manager_id": dept.manager_id,
                    "sort_order": dept.sort_order,
                    "children": self._build_tree(departments, dept.id)
                }
                tree.append(node)
        return tree


class StaffService:
    """人员服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        department_id: Optional[int] = None,
        keyword: Optional[str] = None
    ) -> tuple[List[Staff], int]:
        """获取人员列表"""
        stmt = select(Staff).where(Staff.firm_id == firm_id, Staff.status == 1)

        if department_id:
            stmt = stmt.join(staff_department_table).where(staff_department_table.c.department_id == department_id)

        if keyword:
            stmt = stmt.where(
                (Staff.name.contains(keyword)) | (Staff.employee_no.contains(keyword))
            )

        # 统计总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        # 分页
        stmt = stmt.order_by(Staff.employee_no).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, staff_id: int) -> Optional[Staff]:
        """根据ID获取人员"""
        stmt = select(Staff).where(Staff.id == staff_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, db: AsyncSession, username: str) -> Optional[Staff]:
        """根据用户名获取人员"""
        stmt = select(Staff).where(Staff.username == username)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: StaffCreate) -> Staff:
        """创建人员"""
        staff_data = data.model_dump(exclude={"department_ids"})
        staff = Staff(
            firm_id=firm_id,
            hashed_password=hash_password("Audit@123456"),  # 默认密码
            **staff_data
        )
        db.add(staff)
        await db.flush()

        # 关联部门
        if data.department_ids:
            for dept_id in data.department_ids:
                await db.execute(
                    staff_department_table.insert().values(staff_id=staff.id, department_id=dept_id)
                )
            await db.flush()

        await db.refresh(staff)
        return staff

    async def update(self, db: AsyncSession, staff_id: int, data: StaffUpdate) -> Optional[Staff]:
        """更新人员"""
        staff = await self.get_by_id(db, staff_id)
        if not staff:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(staff, field, value)
        await db.flush()
        await db.refresh(staff)
        return staff

    async def reset_password(self, db: AsyncSession, staff_id: int) -> bool:
        """重置密码"""
        staff = await self.get_by_id(db, staff_id)
        if not staff:
            return False
        staff.hashed_password = hash_password("Audit@123456")
        await db.flush()
        return True

    async def get_staff_roles(self, db: AsyncSession, staff_id: int) -> List[Role]:
        """获取人员角色"""
        stmt = (
            select(Role)
            .join(staff_role_table)
            .where(staff_role_table.c.staff_id == staff_id, Role.status == 1)
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def assign_roles(self, db: AsyncSession, staff_id: int, role_ids: List[int]) -> None:
        """分配角色"""
        # 清除现有关联
        await db.execute(
            staff_role_table.delete().where(staff_role_table.c.staff_id == staff_id)
        )
        # 添加新关联
        for role_id in role_ids:
            await db.execute(
                staff_role_table.insert().values(staff_id=staff_id, role_id=role_id)
            )
        await db.flush()


class RoleService:
    """角色服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20
    ) -> tuple[List[Role], int]:
        """获取角色列表"""
        stmt = (
            select(Role)
            .where(Role.firm_id == firm_id, Role.status == 1)
            .options(selectinload(Role.permissions))
        )

        # 统计总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        # 分页
        stmt = stmt.order_by(Role.id).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, role_id: int) -> Optional[Role]:
        """根据ID获取角色"""
        stmt = select(Role).where(Role.id == role_id).options(selectinload(Role.permissions))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: RoleCreate) -> Role:
        """创建角色"""
        role_data = data.model_dump(exclude={"permission_ids"})
        role = Role(firm_id=firm_id, **role_data)
        db.add(role)
        await db.flush()

        # 关联权限
        if data.permission_ids:
            for perm_id in data.permission_ids:
                await db.execute(
                    role_permission_table.insert().values(role_id=role.id, permission_id=perm_id)
                )
            await db.flush()

        await db.refresh(role)
        return role

    async def update(self, db: AsyncSession, role_id: int, data: RoleUpdate) -> Optional[Role]:
        """更新角色"""
        role = await self.get_by_id(db, role_id)
        if not role:
            return None
        update_data = data.model_dump(exclude_unset=True, exclude={"permission_ids"})
        for field, value in update_data.items():
            setattr(role, field, value)

        # 更新权限关联
        if data.permission_ids is not None:
            await db.execute(
                role_permission_table.delete().where(role_permission_table.c.role_id == role_id)
            )
            for perm_id in data.permission_ids:
                await db.execute(
                    role_permission_table.insert().values(role_id=role_id, permission_id=perm_id)
                )

        await db.flush()
        await db.refresh(role)
        return role

    async def delete(self, db: AsyncSession, role_id: int) -> bool:
        """删除角色"""
        role = await self.get_by_id(db, role_id)
        if not role:
            return False
        role.status = 0
        await db.flush()
        return True

    async def get_role_permissions(self, db: AsyncSession, role_id: int) -> List[Permission]:
        """获取角色权限"""
        stmt = (
            select(Permission)
            .join(role_permission_table)
            .where(role_permission_table.c.role_id == role_id, Permission.status == 1)
            .order_by(Permission.sort_order)
        )
        result = await db.execute(stmt)
        return result.scalars().all()


class PermissionService:
    """权限服务"""

    async def get_tree(self, db: AsyncSession) -> List[Dict]:
        """获取权限树形结构"""
        stmt = select(Permission).where(Permission.status == 1).order_by(Permission.sort_order, Permission.id)
        result = await db.execute(stmt)
        permissions = result.scalars().all()
        return self._build_tree(permissions, parent_id=None)

    def _build_tree(self, permissions: List[Permission], parent_id: Optional[int]) -> List[Dict]:
        """构建权限树"""
        tree = []
        for perm in permissions:
            if perm.parent_id == parent_id:
                node = {
                    "id": perm.id,
                    "perm_name": perm.perm_name,
                    "perm_code": perm.perm_code,
                    "perm_type": perm.perm_type,
                    "resource_url": perm.resource_url,
                    "sort_order": perm.sort_order,
                    "children": self._build_tree(permissions, perm.id)
                }
                tree.append(node)
        return tree


# 服务实例
department_service = DepartmentService()
staff_service = StaffService()
role_service = RoleService()
permission_service = PermissionService()
