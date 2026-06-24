"""
AI适配网关 - FastAPI应用入口
统一大模型接入中间件，兼容OpenAI协议、Claude协议、本地私有化大模型
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.deps import model_router, key_manager, context_manager
from app.api.v1.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 初始化组件
    await key_manager.initialize()
    await model_router.initialize()
    yield
    # 清理资源
    await context_manager.cleanup()


app = FastAPI(
    title="AI适配网关",
    description="智审慧计统一大模型接入中间件",
    version="1.0.0",
    docs_url="/docs",
    lifespan=lifespan,
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "ai-gateway",
        "providers": model_router.get_available_providers(),
    }


@app.get("/")
async def root():
    return {
        "service": "AI适配网关",
        "version": "1.0.0",
        "description": "统一大模型接入中间件",
        "supported_protocols": ["OpenAI", "Claude", "Local"],
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
