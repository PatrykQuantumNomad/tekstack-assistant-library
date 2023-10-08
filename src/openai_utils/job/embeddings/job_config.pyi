import logging
from datetime import datetime, timedelta
from tiktoken import Encoding
from typing import Any, Optional

class StatusTracker:
    successful_requests: int
    failed_requests: int
    retried_requests: int
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    status: str
    requests_in_progress: int
    total_requests: int
    def start_job(self) -> None: ...
    def end_job(self) -> None: ...
    def get_duration(self) -> timedelta: ...
    def log_successful_request(self) -> None: ...
    def log_failed_request(self) -> None: ...
    def log_retried_request(self) -> None: ...
    def increment_requests(self) -> None: ...
    def decrement_requests(self) -> None: ...
    def get_current_status(self) -> dict[str, Any]: ...
    def log_status(self, logger: logging.Logger) -> None: ...
    def __init__(self, status) -> None: ...

class Config:
    api_key: str
    url: str
    encoding: Encoding
    requests_rate_limit_requests: float
    requests_rate_limit_window: float
    tokens_rate_limit: float
    tokens_rate_limit_window: float
    request_queue_maxsize: int
    result_queue_maxsize: int
    failed_queue_maxsize: int
    retry_queue_maxsize: int
    num_workers: int
    input_file: str
    output_file: str
    max_retries: int
    retry_delay: float
    logger: Optional[logging.Logger]
    logging_interval: float
    failed_queue_timeout: float
    result_queue_timeout: float
    @property
    def failed_file(self) -> str: ...
    def validate_file_name(self, file_name: str) -> None: ...
    def __post_init__(self) -> None: ...
    def __init__(self, api_key, url, encoding, requests_rate_limit_requests, requests_rate_limit_window, tokens_rate_limit, tokens_rate_limit_window, request_queue_maxsize, result_queue_maxsize, failed_queue_maxsize, retry_queue_maxsize, num_workers, input_file, output_file, max_retries, retry_delay, logger, logging_interval, failed_queue_timeout, result_queue_timeout) -> None: ...
