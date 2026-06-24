"""
AI适配网关 - 请求限流器
基于滑动窗口的多级限流
"""
import time
from typing import Dict, Optional
from collections import defaultdict

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RateLimiter:
    """请求限流器"""

    def __init__(self):
        # 存储请求记录: {key: [timestamp1, timestamp2, ...]}
        self.minute_records: Dict[str, list] = defaultdict(list)
        self.hour_records: Dict[str, list] = defaultdict(list)
        self.day_records: Dict[str, list] = defaultdict(list)

    def _cleanup_records(self, records: list, window_seconds: int) -> list:
        """清理过期记录"""
        now = time.time()
        cutoff = now - window_seconds
        return [t for t in records if t > cutoff]

    def check_rate_limit(
        self,
        user_id: str,
        provider: Optional[str] = None,
    ) -> Dict[str, any]:
        """
        检查限流状态
        返回: {"allowed": bool, "reason": str, "retry_after": int}
        """
        key = f"{user_id}:{provider}" if provider else user_id
        now = time.time()

        # 检查每分钟限制
        self.minute_records[key] = self._cleanup_records(
            self.minute_records[key], 60
        )
        if len(self.minute_records[key]) >= settings.RATE_LIMIT_PER_MINUTE:
            retry_after = int(60 - (now - self.minute_records[key][0]))
            logger.warning(f"用户 {key} 触发每分钟限流")
            return {
                "allowed": False,
                "reason": "超过每分钟请求限制",
                "retry_after": max(retry_after, 1),
            }

        # 检查每小时限制
        self.hour_records[key] = self._cleanup_records(
            self.hour_records[key], 3600
        )
        if len(self.hour_records[key]) >= settings.RATE_LIMIT_PER_HOUR:
            retry_after = int(3600 - (now - self.hour_records[key][0]))
            logger.warning(f"用户 {key} 触发每小时限流")
            return {
                "allowed": False,
                "reason": "超过每小时请求限制",
                "retry_after": max(retry_after, 1),
            }

        # 检查每日限制
        self.day_records[key] = self._cleanup_records(
            self.day_records[key], 86400
        )
        if len(self.day_records[key]) >= settings.RATE_LIMIT_PER_DAY:
            retry_after = int(86400 - (now - self.day_records[key][0]))
            logger.warning(f"用户 {key} 触发每日限流")
            return {
                "allowed": False,
                "reason": "超过每日请求限制",
                "retry_after": max(retry_after, 1),
            }

        return {"allowed": True, "reason": None, "retry_after": 0}

    def record_request(
        self,
        user_id: str,
        provider: Optional[str] = None,
    ):
        """记录请求"""
        key = f"{user_id}:{provider}" if provider else user_id
        now = time.time()

        self.minute_records[key].append(now)
        self.hour_records[key].append(now)
        self.day_records[key].append(now)

    def get_usage_stats(
        self,
        user_id: str,
        provider: Optional[str] = None,
    ) -> Dict[str, int]:
        """获取使用统计"""
        key = f"{user_id}:{provider}" if provider else user_id

        minute_count = len(self._cleanup_records(self.minute_records[key], 60))
        hour_count = len(self._cleanup_records(self.hour_records[key], 3600))
        day_count = len(self._cleanup_records(self.day_records[key], 86400))

        return {
            "minute_count": minute_count,
            "minute_limit": settings.RATE_LIMIT_PER_MINUTE,
            "hour_count": hour_count,
            "hour_limit": settings.RATE_LIMIT_PER_HOUR,
            "day_count": day_count,
            "day_limit": settings.RATE_LIMIT_PER_DAY,
        }

    def reset(self, user_id: str, provider: Optional[str] = None):
        """重置限流记录"""
        key = f"{user_id}:{provider}" if provider else user_id
        self.minute_records.pop(key, None)
        self.hour_records.pop(key, None)
        self.day_records.pop(key, None)
