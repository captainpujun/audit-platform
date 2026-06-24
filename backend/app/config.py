"""
智审慧计 - 配置管理
"""
from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # 应用基础配置
    APP_TITLE: str = "智审慧计 - API"
    APP_DESCRIPTION: str = "面向大中型会计师事务所全流程数字化审计平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 1

    # CORS配置
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173", "*"]

    # 数据库配置 - 基础业务库
    DB_CORE_HOST: str = "localhost"
    DB_CORE_PORT: int = 3306
    DB_CORE_USER: str = "audit_app"
    DB_CORE_PASSWORD: str = "change_me_in_production"
    DB_CORE_NAME: str = "audit_core"
    DB_CORE_POOL_SIZE: int = 20
    DB_CORE_MAX_OVERFLOW: int = 10

    # 数据库配置 - AI附属库
    DB_AI_HOST: str = "localhost"
    DB_AI_PORT: int = 3306
    DB_AI_USER: str = "audit_app"
    DB_AI_PASSWORD: str = "change_me_in_production"
    DB_AI_NAME: str = "audit_ai"
    DB_AI_POOL_SIZE: int = 10
    DB_AI_MAX_OVERFLOW: int = 5

    @property
    def DB_CORE_URL(self) -> str:
        return (
            f"mysql+aiomysql://{self.DB_CORE_USER}:{self.DB_CORE_PASSWORD}"
            f"@{self.DB_CORE_HOST}:{self.DB_CORE_PORT}/{self.DB_CORE_NAME}"
            f"?charset=utf8mb4"
        )

    @property
    def DB_AI_URL(self) -> str:
        return (
            f"mysql+aiomysql://{self.DB_AI_USER}:{self.DB_AI_PASSWORD}"
            f"@{self.DB_AI_HOST}:{self.DB_AI_PORT}/{self.DB_AI_NAME}"
            f"?charset=utf8mb4"
        )

    @property
    def DB_CORE_URL_SYNC(self) -> str:
        """同步连接URL(用于Alembic迁移)"""
        return (
            f"mysql+pymysql://{self.DB_CORE_USER}:{self.DB_CORE_PASSWORD}"
            f"@{self.DB_CORE_HOST}:{self.DB_CORE_PORT}/{self.DB_CORE_NAME}"
            f"?charset=utf8mb4"
        )

    @property
    def DB_AI_URL_SYNC(self) -> str:
        """同步连接URL(用于Alembic迁移)"""
        return (
            f"mysql+pymysql://{self.DB_AI_USER}:{self.DB_AI_PASSWORD}"
            f"@{self.DB_AI_HOST}:{self.DB_AI_PORT}/{self.DB_AI_NAME}"
            f"?charset=utf8mb4"
        )

    # JWT配置
    JWT_SECRET_KEY: str = "change_me_to_a_random_secret_key"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8小时
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # 文件存储配置
    FILE_STORAGE_TYPE: str = "local"  # local | oss | s3
    FILE_STORAGE_PATH: str = "./uploads"
    FILE_MAX_SIZE: int = 100 * 1024 * 1024  # 100MB

    # AI网关配置
    AI_GATEWAY_URL: str = "http://localhost:8001"
    AI_GATEWAY_API_KEY: str = ""
    AI_DEFAULT_PROVIDER: str = "openai"

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/audit.log"
    LOG_ROTATION: str = "100 MB"
    LOG_RETENTION: str = "30 days"

    # Redis配置(用于缓存和限流)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    @property
    def REDIS_URL(self) -> str:
        auth = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()
