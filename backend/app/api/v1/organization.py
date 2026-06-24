"""
智审慧计 - 组织与人员权限模块路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.schemas.organization import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse,
    StaffCreate,
    StaffUpdate,
    StaffResponse,
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    PermissionResponse,
)
from app.services.organization import (
    DepartmentService,
    StaffService,
    RoleService,
    PermissionService,
)

router = APIRouter()

# 服务实例
dept_service = DepartmentService()
staff_service = StaffService()
role_service = RoleService()
perm_service = PermissionService()


# ==================== 部门管理 ====================

@router.get("/departments", summary="部门树形列表")
async def list_departments(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取部门树形结构"""
    firm_id = current_user.get("firm_id", 1)
    tree = await dept_service.get_tree(db, firm_id)
    return success_response(data=tree)


@router.get("/departments/{dept_id}", summary="部门详情")
async def get_department(
    dept_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取部门详情"""
    dept = await dept_service.get_by_id(db, dept_id)
    if not dept:
        raise AuditException(message="部门不存在", code=404)
    return success_response(data=dept.to_dict())


@router.post("/departments", summary="创建部门")
async def create_department(
    data: DepartmentCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:dept"])),
):
    """创建部门"""
    firm_id = current_user.get("firm_id", 1)
    dept = await dept_service.create(db, firm_id, data)
    return success_response(data=dept.to_dict(), message="部门创建成功")


@router.put("/departments/{dept_id}", summary="更新部门")
async def update_department(
    dept_id: int,
    data: DepartmentUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:dept"])),
):
    """更新部门"""
    dept = await dept_service.update(db, dept_id, data)
    if not dept:
        raise AuditException(message="部门不存在", code=404)
    return success_response(data=dept.to_dict(), message="部门更新成功")


@router.delete("/departments/{dept_id}", summary="删除部门")
async def delete_department(
    dept_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:dept"])),
):
    """删除部门(软删除)"""
    success = await dept_service.delete(db, dept_id)
    if not success:
        raise AuditException(message="部门不存在", code=404)
    return success_response(message="部门删除成功")


@router.get("/departments/{dept_id}/staff", summary="部门人员列表")
async def list_department_staff(
    dept_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取部门下的人员列表"""
    staff_list = await dept_service.get_department_staff(db, dept_id)
    return success_response(data=[s.to_dict() for s in staff_list])


# ==================== 人员管理 ====================

@router.get("/staff", summary="人员列表")
async def list_staff(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    dept_id: Optional[int] = None,
    status: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取人员列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await staff_service.get_list(
        db, firm_id, page=page, page_size=page_size,
        keyword=keyword, department_id=dept_id
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/staff/{staff_id}", summary="人员详情")
async def get_staff(
    staff_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取人员详情"""
    staff = await staff_service.get_by_id(db, staff_id)
    if not staff:
        raise AuditException(message="人员不存在", code=404)
    return success_response(data=staff.to_dict())


@router.post("/staff", summary="创建人员")
async def create_staff(
    data: StaffCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:staff"])),
):
    """创建人员"""
    firm_id = current_user.get("firm_id", 1)
    staff = await staff_service.create(db, firm_id, data)
    return success_response(data=staff.to_dict(), message="人员创建成功")


@router.put("/staff/{staff_id}", summary="更新人员")
async def update_staff(
    staff_id: int,
    data: StaffUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:staff"])),
):
    """更新人员"""
    staff = await staff_service.update(db, staff_id, data)
    if not staff:
        raise AuditException(message="人员不存在", code=404)
    return success_response(data=staff.to_dict(), message="人员更新成功")


@router.delete("/staff/{staff_id}", summary="删除人员")
async def delete_staff(
    staff_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:staff"])),
):
    """删除人员(软删除)"""
    success = await staff_service.delete(db, staff_id)
    if not success:
        raise AuditException(message="人员不存在", code=404)
    return success_response(message="人员删除成功")


@router.post("/staff/{staff_id}/reset-password", summary="重置密码")
async def reset_staff_password(
    staff_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:staff"])),
):
    """重置人员密码为默认值"""
    success = await staff_service.reset_password(db, staff_id)
    if not success:
        raise AuditException(message="人员不存在", code=404)
    return success_response(message="密码已重置为默认值 Audit@123456")


@router.get("/staff/{staff_id}/roles", summary="人员角色列表")
async def get_staff_roles(
    staff_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取人员的角色列表"""
    roles = await staff_service.get_staff_roles(db, staff_id)
    return success_response(data=[r.to_dict() for r in roles])


@router.post("/staff/{staff_id}/roles", summary="分配人员角色")
async def assign_staff_roles(
    staff_id: int,
    role_ids: List[int],
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:staff"])),
):
    """分配人员角色"""
    success = await staff_service.assign_roles(db, staff_id, role_ids)
    if not success:
        raise AuditException(message="人员不存在", code=404)
    return success_response(message="角色分配成功")


# ==================== 角色管理 ====================

@router.get("/roles", summary="角色列表")
async def list_roles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取角色列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await role_service.get_list(db, firm_id, page=page, page_size=page_size)
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/roles/{role_id}", summary="角色详情")
async def get_role(
    role_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取角色详情"""
    role = await role_service.get_by_id(db, role_id)
    if not role:
        raise AuditException(message="角色不存在", code=404)
    return success_response(data=role.to_dict())


@router.post("/roles", summary="创建角色")
async def create_role(
    data: RoleCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:role"])),
):
    """创建角色"""
    firm_id = current_user.get("firm_id", 1)
    role = await role_service.create(db, firm_id, data)
    return success_response(data=role.to_dict(), message="角色创建成功")


@router.put("/roles/{role_id}", summary="更新角色")
async def update_role(
    role_id: int,
    data: RoleUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:role"])),
):
    """更新角色"""
    role = await role_service.update(db, role_id, data)
    if not role:
        raise AuditException(message="角色不存在", code=404)
    return success_response(data=role.to_dict(), message="角色更新成功")


@router.delete("/roles/{role_id}", summary="删除角色")
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(require_permissions(["system:org:role"])),
):
    """删除角色"""
    success = await role_service.delete(db, role_id)
    if not success:
        raise AuditException(message="角色不存在", code=404)
    return success_response(message="角色删除成功")


@router.get("/roles/{role_id}/permissions", summary="角色权限列表")
async def get_role_permissions(
    role_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取角色的权限列表"""
    permissions = await role_service.get_role_permissions(db, role_id)
    return success_response(data=[p.to_dict() for p in permissions])


# ==================== 权限管理 ====================

@router.get("/permissions", summary="权限树")
async def list_permissions(
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取权限树"""
    tree = await perm_service.get_tree(db)
    return success_response(data=tree)
