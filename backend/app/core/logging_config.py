"""日志配置"""
import logging
import sys
from app.core.config import settings


def setup_logging():
    """配置应用日志"""
    log_level = logging.DEBUG if settings.DEBUG else logging.INFO

    # 主应用日志
    logger = logging.getLogger("shimmer")
    logger.setLevel(log_level)

    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)-7s %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # SQLAlchemy 日志（仅在 debug 模式输出）
    if settings.DEBUG:
        sql_logger = logging.getLogger("sqlalchemy.engine")
        sql_logger.setLevel(logging.WARNING)

    # uvicorn 日志
    uvicorn_logger = logging.getLogger("uvicorn")
    uvicorn_logger.setLevel(log_level)

    return logger
