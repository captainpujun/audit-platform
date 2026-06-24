"""
AI适配网关 - 配置管理
"""
from typing import Dict, List, Optional
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class ProviderConfig(BaseModel):
    """模型提供商配置"""
    api_key: str = ""
    api_endpoint: str = ""
    api_version: Optional[str] = None
    max_tokens: int = 4096
    temperature: float = 0.7
    timeout: int = 60
    max_retries: int = 3


class Settings(BaseSettings):
    """AI网关配置"""

    # 应用基础配置
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    DEBUG: bool = True

    # ==================== OpenAI配置 ====================
    OPENAI_API_KEY: str = ""
    OPENAI_API_ENDPOINT: str = "https://api.openai.com/v1"
    OPENAI_DEFAULT_MODEL: str = "gpt-4o"
    OPENAI_MAX_TOKENS: int = 128000
    OPENAI_TEMPERATURE: float = 0.7
    OPENAI_TIMEOUT: int = 60

    # ==================== Claude配置 ====================
    CLAUDE_API_KEY: str = ""
    CLAUDE_API_ENDPOINT: str = "https://api.anthropic.com/v1"
    CLAUDE_DEFAULT_MODEL: str = "claude-3-5-sonnet-20241022"
    CLAUDE_MAX_TOKENS: int = 200000
    CLAUDE_TEMPERATURE: float = 0.7
    CLAUDE_TIMEOUT: int = 60

    # ==================== 本地私有化模型配置 ====================
    LOCAL_API_ENDPOINT: str = "http://localhost:11434"
    LOCAL_DEFAULT_MODEL: str = "qwen2.5:14b"
    LOCAL_MAX_TOKENS: int = 32000
    LOCAL_TEMPERATURE: float = 0.7
    LOCAL_TIMEOUT: int = 120

    # ==================== 限流配置 ====================
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    RATE_LIMIT_PER_DAY: int = 10000

    # ==================== 缓存配置 ====================
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 1小时

    # ==================== 上下文配置 ====================
    DEFAULT_CONTEXT_WINDOW: int = 10
    MAX_CONTEXT_WINDOW: int = 50
    CONTEXT_EXPIRE_HOURS: int = 24

    # ==================== 日志配置 ====================
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/ai_gateway.log"

    # ==================== 默认提供商 ====================
    DEFAULT_PROVIDER: str = "openai"

    def get_provider_config(self, provider: str) -> ProviderConfig:
        """获取提供商配置"""
        configs = {
            "openai": ProviderConfig(
                api_key=self.OPENAI_API_KEY,
                api_endpoint=self.OPENAI_API_ENDPOINT,
                max_tokens=self.OPENAI_MAX_TOKENS,
                temperature=self.OPENAI_TEMPERATURE,
                timeout=self.OPENAI_TIMEOUT,
            ),
            "claude": ProviderConfig(
                api_key=self.CLAUDE_API_KEY,
                api_endpoint=self.CLAUDE_API_ENDPOINT,
                max_tokens=self.CLAUDE_MAX_TOKENS,
                temperature=self.CLAUDE_TEMPERATURE,
                timeout=self.CLAUDE_TIMEOUT,
            ),
            "local": ProviderConfig(
                api_key="",
                api_endpoint=self.LOCAL_API_ENDPOINT,
                max_tokens=self.LOCAL_MAX_TOKENS,
                temperature=self.LOCAL_TEMPERATURE,
                timeout=self.LOCAL_TIMEOUT,
            ),
        }
        return configs.get(provider, configs["openai"])

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
