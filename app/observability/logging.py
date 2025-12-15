import logging
import os
import sys
import time
import uuid

import structlog
from structlog.contextvars import bind_contextvars, clear_contextvars


def setup_structlog():
   
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_path = os.getenv("APP_LOG_PATH", "./logs/app.jsonl")
    os.makedirs(os.path.dirname(log_path) or ".", exist_ok=True)

    root = logging.getLogger()
    root.setLevel(log_level)
    root.handlers.clear()

    fmt = logging.Formatter("%(message)s")

    h_stdout = logging.StreamHandler(sys.stdout)
    h_stdout.setFormatter(fmt)
    root.addHandler(h_stdout)

    h_file = logging.FileHandler(log_path, encoding="utf-8")
    h_file.setFormatter(fmt)
    root.addHandler(h_file)

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(getattr(logging, log_level, logging.INFO)),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def new_request_id() -> str:
    return str(uuid.uuid4())


def bind_request_context(request_id: str, method: str, path: str, client_ip: str | None):
    clear_contextvars()
    bind_contextvars(
        request_id=request_id,
        method=method,
        path=path,
        client_ip=client_ip,
    )


def bind_user_context(user_id: int | None, role: str | None):
    bind_contextvars(user_id=user_id, role=role)


def clear_request_context():
    clear_contextvars()


def now_ms() -> int:
    return int(time.time() * 1000)
