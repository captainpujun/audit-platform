"""
智审慧计 - FastAPI 应用入口
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.core.exceptions import AuditException, audit_exception_handler
from app.db.session import init_db, close_db
from app.api.v1.api import api_router
from app.utils.logger import setup_logger

# 初始化日志
logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("智审慧计服务启动中...")
    # 初始化数据库连接（优雅降级，不阻塞启动）
    try:
        await init_db()
        logger.info("数据库连接初始化完成")
    except Exception as e:
        logger.warning(f"数据库初始化异常，服务将以受限模式启动: {e}")
    yield
    # 关闭数据库连接
    try:
        await close_db()
    except Exception:
        pass
    logger.info("智审慧计服务已停止")


def create_app() -> FastAPI:
    """创建FastAPI应用实例"""
    app = FastAPI(
        title=settings.APP_TITLE,
        description=settings.APP_DESCRIPTION,
        version=settings.APP_VERSION,
        docs_url="/api/docs" if settings.DEBUG else None,
        redoc_url="/api/redoc" if settings.DEBUG else None,
        openapi_url="/api/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )

    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册异常处理器
    app.add_exception_handler(AuditException, audit_exception_handler)

    # 注册路由
    app.include_router(api_router, prefix="/api/v1")

    # 健康检查
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "audit-platform"}

    # 根路由
    @app.get("/")
    async def root():
        return {
            "service": "智审慧计",
            "version": settings.APP_VERSION,
            "docs": "/api/docs",
        }

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        workers=settings.WORKERS,
    )
