"""
智审慧计 - 日志模块
统一日志配置，支持文件轮转和结构化日志
"""
import sys
from pathlib import Path
from loguru import logger

from app.config import settings


def setup_logger(name: str = None):
    """配置日志系统"""

    # 移除默认处理器
    logger.remove()

    # 控制台输出格式
    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # 文件输出格式
    file_format = (
        "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
        "{level: <8} | "
        "{name}:{function}:{line} | "
        "{message}"
    )

    # 添加控制台处理器
    logger.add(
        sys.stdout,
        format=console_format,
        level=settings.LOG_LEVEL,
        colorize=True,
    )

    # 确保日志目录存在
    log_path = Path(settings.LOG_FILE).parent
    log_path.mkdir(parents=True, exist_ok=True)

    # 添加文件处理器 - 普通日志
    logger.add(
        settings.LOG_FILE,
        format=file_format,
        level=settings.LOG_LEVEL,
        rotation=settings.LOG_ROTATION,
        retention=settings.LOG_RETENTION,
        compression="zip",
        encoding="utf-8",
    )

    # 添加文件处理器 - 错误日志
    logger.add(
        settings.LOG_FILE.replace(".log", "_error.log"),
        format=file_format,
        level="ERROR",
        rotation=settings.LOG_ROTATION,
        retention=settings.LOG_RETENTION,
        compression="zip",
        encoding="utf-8",
    )

    # 添加文件处理器 - AI调用日志
    logger.add(
        "./logs/ai_calls.log",
        format=file_format,
        level="INFO",
        rotation="50 MB",
        retention="90 days",
        compression="zip",
        encoding="utf-8",
        filter=lambda record: "ai_gateway" in record["name"],
    )

    return logger


def get_logger(name: str):
    """获取命名日志器"""
    return logger.bind(name=name)
