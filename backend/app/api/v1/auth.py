"""
智审慧计 - 认证模块路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
    verify_token,
    get_current_user,
)
from app.core.response import success_response
from app.core.exceptions import AuthenticationException
from app.services.organization import StaffService
from app.schemas.auth import LoginRequest, RefreshRequest

router = APIRouter()

staff_service = StaffService()


@router.post("/login")
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_core_session),
):
    """用户登录"""
    # 查询用户
    staff = await staff_service.get_by_username(db, login_data.username)
    if not staff:
        raise AuthenticationException("用户名或密码错误")

    # 验证密码
    if not verify_password(login_data.password, staff.hashed_password):
        raise AuthenticationException("用户名或密码错误")

    # 构建token数据
    token_data = {
        "sub": str(staff.id),
        "username": staff.username,
        "firm_id": staff.firm_id,
        "permissions": ["*"],  # TODO: 从角色权限表动态加载
    }
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return success_response(
        data={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": staff.id,
                "username": staff.username,
                "name": staff.name,
                "firm_id": staff.firm_id,
            },
        }
    )


@router.post("/refresh")
async def refresh_token(
    refresh_data: RefreshRequest,
    db: AsyncSession = Depends(get_core_session),
):
    """刷新令牌"""
    try:
        payload = verify_token(refresh_data.refresh_token)
        if payload.get("type") != "refresh":
            raise AuthenticationException("无效的刷新令牌")

        # 生成新的access_token
        token_data = {
            "sub": payload.get("sub"),
            "username": payload.get("username"),
            "firm_id": payload.get("firm_id"),
            "permissions": payload.get("permissions", []),
        }
        new_access_token = create_access_token(token_data)

        return success_response(
            data={
                "access_token": new_access_token,
                "token_type": "bearer",
            }
        )
    except Exception:
        raise AuthenticationException("刷新令牌已过期或无效")


@router.get("/me")
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_core_session),
):
    """获取当前用户信息"""
    user_id = int(current_user.get("user_id", 0))
    staff = await staff_service.get_by_id(db, user_id)
    if staff:
        return success_response(data={
            "id": staff.id,
            "username": staff.username,
            "name": staff.name,
            "firm_id": staff.firm_id,
            "employee_no": staff.employee_no,
            "position": staff.position,
            "phone": staff.phone,
            "email": staff.email,
            "permissions": current_user.get("permissions", []),
        })
    return success_response(data=current_user)


@router.post("/logout")
async def logout(
    current_user: dict = Depends(get_current_user),
):
    """用户登出"""
    # TODO: 将token加入黑名单(需要Redis支持)
    return success_response(message="登出成功")
