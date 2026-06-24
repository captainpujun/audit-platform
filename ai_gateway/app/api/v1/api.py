"""
AI适配网关 - V1路由聚合
"""
from fastapi import APIRouter

from app.api.v1 import chat, models

api_router = APIRouter()

api_router.include_router(chat.router, prefix="/chat", tags=["对话接口"])
api_router.include_router(models.router, prefix="/models", tags=["模型管理"])
