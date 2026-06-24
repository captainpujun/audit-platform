"""
AI适配网关 - 模型管理接口
"""
from typing import Optional
from fastapi import APIRouter, Header

from app.deps import model_router, key_manager, rate_limiter

router = APIRouter()


@router.get("/list", summary="模型列表")
async def list_models():
    """获取所有可用模型"""
    return {
        "providers": model_router.get_available_providers(),
        "models": model_router.get_all_models(),
    }


@router.get("/providers", summary="提供商列表")
async def list_providers():
    """获取所有提供商状态"""
    providers = []
    for name in model_router.providers:
        provider = model_router.providers[name]
        providers.append({
            "name": name,
            "is_available": provider.is_available,
            "supported_models": provider.get_supported_models(),
        })
    return {"providers": providers}


@router.post("/providers/{provider}/health", summary="提供商健康检查")
async def check_provider_health(provider: str):
    """检查提供商健康状态"""
    if provider not in model_router.providers:
        return {"provider": provider, "status": "not_found"}

    provider_instance = model_router.providers[provider]
    is_healthy = await provider_instance.check_health()

    return {
        "provider": provider,
        "status": "healthy" if is_healthy else "unhealthy",
    }


@router.get("/usage", summary="使用统计")
async def get_usage(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    """获取使用统计"""
    user_id = x_user_id or "anonymous"

    return {
        "user_id": user_id,
        "rate_limit": rate_limiter.get_usage_stats(user_id),
        "api_keys": key_manager.get_usage_summary(),
    }


@router.get("/usage/{provider}", summary="提供商使用统计")
async def get_provider_usage(provider: str):
    """获取指定提供商的使用统计"""
    return key_manager.get_usage_summary(provider)
