from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(level:str="INFO") -> None:
    """配置彩色控制台日志"""
    log_level = _log_level(level)

    # python标准库logging，省略名字返回根logger，为多个模块日志的共用出口
    root_logger= logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.handlers.clear()

    # 定义控制台日志输出对象
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(
        logging.Formatter("%(message)s")
    )

    # 输出root_logger的多模块共用日志到控制台
    root_logger.addHandler(console_handler)

    # 配置 structlog ，用于logging输出控制台展示
    processors: list[Any] =[
        #  合并request_id、conversation_id 等上下文变量
        structlog.contextvars.merge_contextvars,
        # 添加日志名称
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S",utc= False),
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.dev.ConsoleRenderer(colors=True),
    ]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO
        if log_level == logging.DEBUG
        else logging.WARNING
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """ 获取日志模块，每个python文件生成对应模块的logger对象 """
    return structlog.get_logger(name)

def _log_level(level:str):
    return getattr(logging,level.strip().upper(),logging.INFO)


