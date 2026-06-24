"""
AI适配网关 - 密钥管理
安全存储和管理API密钥，支持加密、轮换、预算控制
"""
import os
import base64
from typing import Dict, Optional
from cryptography.fernet import Fernet
from datetime import datetime

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class KeyManager:
    """密钥管理器"""

    def __init__(self):
        self.encryption_key = os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())
        self._fernet = Fernet(self.encryption_key.encode() if isinstance(self.encryption_key, str) else self.encryption_key)
        self.keys: Dict[str, dict] = {}
        self.usage: Dict[str, dict] = {}

    async def initialize(self):
        """初始化密钥管理器"""
        # 从配置加载密钥
        if settings.OPENAI_API_KEY:
            self.register_key("openai", settings.OPENAI_API_KEY)
        if settings.CLAUDE_API_KEY:
            self.register_key("claude", settings.CLAUDE_API_KEY)

        logger.info(f"密钥管理器初始化完成，已注册 {len(self.keys)} 个密钥")

    def register_key(
        self,
        provider: str,
        api_key: str,
        monthly_budget: Optional[float] = None,
    ):
        """注册API密钥"""
        encrypted_key = self._encrypt(api_key)
        masked_key = self._mask_key(api_key)

        self.keys[provider] = {
            "encrypted_key": encrypted_key,
            "masked_key": masked_key,
            "monthly_budget": monthly_budget,
            "registered_at": datetime.utcnow().isoformat(),
        }

        self.usage[provider] = {
            "total_calls": 0,
            "total_tokens": 0,
            "total_cost": 0.0,
            "month_cost": 0.0,
        }

        logger.info(f"已注册 {provider} 密钥: {masked_key}")

    def get_key(self, provider: str) -> Optional[str]:
        """获取解密后的API密钥"""
        if provider not in self.keys:
            return None
        encrypted_key = self.keys[provider]["encrypted_key"]
        return self._decrypt(encrypted_key)

    def _encrypt(self, text: str) -> str:
        """加密"""
        return self._fernet.encrypt(text.encode()).decode()

    def _decrypt(self, encrypted_text: str) -> str:
        """解密"""
        return self._fernet.decrypt(encrypted_text.encode()).decode()

    def _mask_key(self, key: str) -> str:
        """脱敏显示"""
        if len(key) <= 8:
            return "***"
        return f"{key[:4]}...{key[-4:]}"

    def record_usage(
        self,
        provider: str,
        tokens: int,
        cost: float = 0.0,
    ):
        """记录使用量"""
        if provider in self.usage:
            self.usage[provider]["total_calls"] += 1
            self.usage[provider]["total_tokens"] += tokens
            self.usage[provider]["total_cost"] += cost
            self.usage[provider]["month_cost"] += cost

    def check_budget(self, provider: str) -> bool:
        """检查预算是否超限"""
        if provider not in self.keys:
            return True

        budget = self.keys[provider].get("monthly_budget")
        if budget is None:
            return True

        month_cost = self.usage.get(provider, {}).get("month_cost", 0.0)
        return month_cost < budget

    def get_usage_summary(self, provider: Optional[str] = None) -> Dict:
        """获取使用摘要"""
        if provider:
            return {
                "provider": provider,
                "masked_key": self.keys.get(provider, {}).get("masked_key", "***"),
                "usage": self.usage.get(provider, {}),
            }

        summary = {}
        for p in self.keys:
            summary[p] = {
                "masked_key": self.keys[p]["masked_key"],
                "usage": self.usage.get(p, {}),
            }
        return summary

    def rotate_key(self, provider: str, new_key: str):
        """轮换密钥"""
        if provider in self.keys:
            old_masked = self.keys[provider]["masked_key"]
            self.register_key(
                provider,
                new_key,
                self.keys[provider].get("monthly_budget"),
            )
            logger.info(f"密钥已轮换: {provider} ({old_masked} -> {self._mask_key(new_key)})")
