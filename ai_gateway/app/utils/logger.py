"""
AI适配网关 - 日志工具
基于 loguru 的统一日志配置
"""
import sys
import os
from loguru import logger as _logger


# 移除默认handler
_logger.remove()

# 控制台输出（带颜色）
_logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
    colorize=True,
)

# 文件输出（自动轮转）
_log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
os.makedirs(_log_dir, exist_ok=True)

_logger.add(
    os.path.join(_log_dir, "ai_gateway_{time:YYYY-MM-DD}.log"),
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG",
    rotation="100 MB",
    retention="30 days",
    compression="zip",
    encoding="utf-8",
)


def get_logger(name: str = __name__):
    """获取logger实例"""
    return _logger.bind(module=name)
