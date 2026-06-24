"""
AI适配网关 - 全局依赖注入
将全局组件实例集中管理，避免循环导入
"""
from app.core.router import ModelRouter
from app.core.rate_limiter import RateLimiter
from app.core.key_manager import KeyManager
from app.core.context_manager import ContextManager

# 全局组件实例（延迟初始化，lifespan 中调用 initialize）
model_router = ModelRouter()
rate_limiter = RateLimiter()
key_manager = KeyManager()
context_manager = ContextManager()
