import logging.config
import os


def setup_logging(level: str | None = None) -> None:
    """整個 app 只呼叫一次：log 統一輸出到 stderr，由 podman logs 收集"""
    level = (level or os.environ.get("LOG_LEVEL") or "INFO").upper()
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,  # 不要把 gunicorn 和 SQLAlchemy 已經建立的 logger 關掉
            "formatters": {
                "default": {
                    "format": "%(asctime)s %(levelname)s [%(name)s] %(message)s",
                },
            },
            "handlers": {
                "stderr": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                },
            },
            "root": {"level": level, "handlers": ["stderr"]},
        }
    )
