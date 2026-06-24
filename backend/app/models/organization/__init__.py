"""
智审慧计 - 组织与人员权限 ORM模型
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

# 人员-部门 关联表
staff_department_table = Table(
    "staff_department",
    BaseModel.metadata,
    Column("staff_id", BigInteger, ForeignKey("staff.id"), primary_key=True),
    Column("department_id", BigInteger, ForeignKey("department.id"), primary_key=True),
)

# 角色-权限 关联表
role_permission_table = Table(
    "role_permission",
    BaseModel.metadata,
    Column("role_id", BigInteger, ForeignKey("role.id"), primary_key=True),
    Column("permission_id", BigInteger, ForeignKey("permission.id"), primary_key=True),
)

# 人员-角色 关联表
staff_role_table = Table(
    "staff_role",
    BaseModel.metadata,
    Column("staff_id", BigInteger, ForeignKey("staff.id"), primary_key=True),
    Column("role_id", BigInteger, ForeignKey("role.id"), primary_key=True),
)


class Firm(BaseModel):
    """会计师事务所"""
    __tablename__ = "firm"

    firm_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="事务所名称")
    firm_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="事务所编码")
    unified_credit_code: Mapped[Optional[str]] = mapped_column(String(18), comment="统一社会信用代码")
    legal_representative: Mapped[Optional[str]] = mapped_column(String(50))
    contact_phone: Mapped[Optional[str]] = mapped_column(String(20))
    address: Mapped[Optional[str]] = mapped_column(String(500))
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-正常 0-禁用")

    # 关系
    departments: Mapped[List["Department"]] = relationship(back_populates="firm")
    staff_list: Mapped[List["Staff"]] = relationship(back_populates="firm")


class Department(BaseModel):
    """部门"""
    __tablename__ = "department"

    firm_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("firm.id"), nullable=False)
    dept_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="部门名称")
    dept_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="部门编码")
    dept_type: Mapped[int] = mapped_column(Integer, nullable=False, comment="部门类型: 1-合伙人办公室 2-审计部 3-质控部 4-技术支持部 5-行政部")
    parent_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("department.id"), comment="上级部门ID")
    manager_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("staff.id"), comment="部门负责人ID")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-正常 0-禁用")

    # 关系
    firm: Mapped["Firm"] = relationship(back_populates="departments")
    parent: Mapped[Optional["Department"]] = relationship(remote_side="Department.id", back_populates="children")
    children: Mapped[List["Department"]] = relationship(back_populates="parent")
    staff_list: Mapped[List["Staff"]] = relationship(secondary=staff_department_table, back_populates="departments")


class Staff(BaseModel):
    """人员"""
    __tablename__ = "staff"

    firm_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("firm.id"), nullable=False)
    employee_no: Mapped[str] = mapped_column(String(50), nullable=False, comment="工号")
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="姓名")
    gender: Mapped[Optional[int]] = mapped_column(Integer, comment="性别: 1-男 2-女")
    id_card: Mapped[Optional[str]] = mapped_column(String(18), comment="身份证号")
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    email: Mapped[Optional[str]] = mapped_column(String(100))
    position: Mapped[Optional[str]] = mapped_column(String(100), comment="职务")
    title: Mapped[Optional[str]] = mapped_column(String(100), comment="职称")
    cpa_no: Mapped[Optional[str]] = mapped_column(String(50), comment="CPA证书编号")
    qualification_level: Mapped[int] = mapped_column(Integer, default=1, comment="资质等级: 1-助理 2-审计员 3-项目经理 4-高级经理 5-合伙人")
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="登录用户名")
    hashed_password: Mapped[str] = mapped_column(String(200), nullable=False, comment="加密密码")
    hire_date: Mapped[Optional[str]] = mapped_column(String(20), comment="入职日期")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-正常 0-禁用")

    # 关系
    firm: Mapped["Firm"] = relationship(back_populates="staff_list")
    departments: Mapped[List["Department"]] = relationship(secondary=staff_department_table, back_populates="staff_list")
    roles: Mapped[List["Role"]] = relationship(secondary=staff_role_table, back_populates="staff_list")


class Role(BaseModel):
    """角色"""
    __tablename__ = "role"

    firm_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("firm.id"), nullable=False)
    role_name: Mapped[str] = mapped_column(String(50), nullable=False, comment="角色名称")
    role_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="角色编码")
    role_type: Mapped[int] = mapped_column(Integer, nullable=False, comment="角色类型: 1-系统角色 2-自定义角色")
    description: Mapped[Optional[str]] = mapped_column(String(500))
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-正常 0-禁用")

    # 关系
    permissions: Mapped[List["Permission"]] = relationship(secondary=role_permission_table, back_populates="roles")
    staff_list: Mapped[List["Staff"]] = relationship(secondary=staff_role_table, back_populates="roles")


class Permission(BaseModel):
    """权限"""
    __tablename__ = "permission"

    parent_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("permission.id"), comment="上级权限ID")
    perm_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="权限名称")
    perm_code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, comment="权限编码")
    perm_type: Mapped[int] = mapped_column(Integer, nullable=False, comment="权限类型: 1-菜单 2-按钮 3-接口")
    resource_url: Mapped[Optional[str]] = mapped_column(String(200), comment="资源URL")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-正常 0-禁用")

    # 关系
    parent: Mapped[Optional["Permission"]] = relationship(remote_side="Permission.id", back_populates="children")
    children: Mapped[List["Permission"]] = relationship(back_populates="parent")
    roles: Mapped[List["Role"]] = relationship(secondary=role_permission_table, back_populates="permissions")
