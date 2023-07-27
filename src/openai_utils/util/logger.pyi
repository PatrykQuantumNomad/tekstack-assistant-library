import logging
from tenacity import RetryCallState as RetryCallState
from typing import Any, Optional

class AppLogger:
    logger: Optional[logging.Logger]
    @classmethod
    def get_logger(cls) -> logging.Logger: ...
    @classmethod
    def debug(cls, message: str, *args: Any, **kwargs: Any) -> None: ...
    @staticmethod
    def log_retry_attempt(retry_state: RetryCallState) -> None: ...
