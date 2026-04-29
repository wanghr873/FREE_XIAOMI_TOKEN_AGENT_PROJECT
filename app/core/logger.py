from loguru import logger
from app.core.config import settings


def setup_logger(log_level: str = None, log_file: str = None):
    """
    配置日志系统
    
    Args:
        log_level: 日志级别,默认从配置读取
        log_file: 日志文件路径,默认从配置读取
    """
    log_level = log_level or settings.LOG_LEVEL
    log_file = log_file or settings.LOG_FILE
    
    # 移除默认handler
    logger.remove()
    
    # 控制台输出 - 彩色格式
    logger.add(
        lambda msg: print(msg, end=""),
        level=log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        colorize=True,
    )
    
    # 文件输出 - 详细格式
    logger.add(
        log_file,
        level=log_level,
        rotation="10 MB",      # 文件大小达到10MB时轮转
        retention="7 days",    # 保留7天
        compression="zip",     # 压缩旧日志
        format=(
            "{time:YYYY-MM-DD HH:mm:ss} | "
            "{level: <8} | "
            "{name}:{function}:{line} - "
            "{message}"
        ),
        encoding="utf-8",
    )
    
    logger.info("Logger configured successfully")
    logger.debug(f"Log level: {log_level}, Log file: {log_file}")


# 导出logger实例供其他模块使用
__all__ = ["logger", "setup_logger"]
