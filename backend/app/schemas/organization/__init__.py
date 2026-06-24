"""
智审慧计 - 组织与人员权限 Schema
"""
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 部门 ====================

class DepartmentBase(BaseModel):
    """部门基础模型"""
    dept_name: str = Field(..., max_length=100, description="部门名称")
    dept_code: str = Field(..., max_length=50, description="部门编码")
    dept_type: int = Field(..., description="部门类型: 1-合伙人办公室 2-审计部 3-质控部 4-技术支持部 5-行政部")
    parent_id: Optional[int] = Field(None, description="上级部门ID")
    manager_id: Optional[int] = Field(None, description="部门负责人ID")


class DepartmentCreate(DepartmentBase):
    """创建部门请求"""
    pass


class DepartmentUpdate(BaseModel):
    """更新部门请求"""
    dept_name: Optional[str] = Field(None, max_length=100)
    dept_type: Optional[int] = None
    parent_id: Optional[int] = None
    manager_id: Optional[int] = None
    status: Optional[int] = None


class DepartmentResponse(DepartmentBase):
    """部门响应模型"""
    id: int
    firm_id: int
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 人员 ====================

class StaffBase(BaseModel):
    """人员基础模型"""
    employee_no: str = Field(..., max_length=50, description="工号")
    name: str = Field(..., max_length=50, description="姓名")
    gender: Optional[int] = Field(None, description="性别: 1-男 2-女")
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    position: Optional[str] = Field(None, max_length=100, description="职务")
    title: Optional[str] = Field(None, max_length=100, description="职称")
    cpa_no: Optional[str] = Field(None, max_length=50, description="CPA证书编号")
    qualification_level: int = Field(1, description="资质等级: 1-助理 2-审计员 3-项目经理 4-高级经理 5-合伙人")


class StaffCreate(StaffBase):
    """创建人员请求"""
    id_card: Optional[str] = Field(None, max_length=18)
    department_ids: Optional[list[int]] = Field(None, description="所属部门ID列表")


class StaffUpdate(BaseModel):
    """更新人员请求"""
    name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = None
    email: Optional[str] = None
    position: Optional[str] = None
    title: Optional[str] = None
    cpa_no: Optional[str] = None
    qualification_level: Optional[int] = None
    status: Optional[int] = None


class StaffResponse(StaffBase):
    """人员响应模型"""
    id: int
    firm_id: int
    hire_date: Optional[datetime]
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 角色 ====================

class RoleBase(BaseModel):
    """角色基础模型"""
    role_name: str = Field(..., max_length=50, description="角色名称")
    role_code: str = Field(..., max_length=50, description="角色编码")
    role_type: int = Field(..., description="角色类型: 1-系统角色 2-自定义角色")
    description: Optional[str] = Field(None, max_length=500)


class RoleCreate(RoleBase):
    """创建角色请求"""
    permission_ids: Optional[list[int]] = Field(None, description="权限ID列表")


class RoleUpdate(BaseModel):
    """更新角色请求"""
    role_name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[int] = None
    permission_ids: Optional[list[int]] = None


class RoleResponse(RoleBase):
    """角色响应模型"""
    id: int
    firm_id: int
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 权限 ====================

class PermissionResponse(BaseModel):
    """权限响应模型"""
    id: int
    parent_id: Optional[int]
    perm_name: str
    perm_code: str
    perm_type: int
    resource_url: Optional[str]
    sort_order: int
    status: int
    children: Optional[list["PermissionResponse"]] = None

    class Config:
        from_attributes = True
