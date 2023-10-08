"""
Description:
This module contains classes for tracking the status and config of the jobs.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Optional
from urllib.parse import urlparse

from tiktoken import Encoding


@dataclass
class StatusTracker:
    """Tracks and logs the status of requests in the AsyncJSONLProcessor.

    Attributes:
        successful_requests (int): Number of requests that were processed successfully.
        failed_requests (int): Number of requests that failed.
        retried_requests (int): Number of requests that were retried.
        start_time (datetime, optional): The start time of the job.
        end_time (datetime, optional): The end time of the job.
        status (str): The current status of the job.
        requests_in_progress (int): The number of requests currently being processed.
        total_requests (int): The total number of requests in the job.

    Note:
        This class is designed to be used within the AsyncJSONLProcessor to keep track of
        the status of requests as they are processed.
    """

    successful_requests: int = field(default=0, init=False)
    failed_requests: int = field(default=0, init=False)
    retried_requests: int = field(default=0, init=False)
    start_time: Optional[datetime] = field(default=None, init=False)
    end_time: Optional[datetime] = field(default=None, init=False)
    status: str = "Not Started"
    requests_in_progress: int = field(default=0, init=False)
    total_requests: int = field(default=0, init=False)

    def start_job(self):
        """Set the start time of the job to the current time."""
        self.start_time = datetime.now()
        self.status = "In Progress"

    def end_job(self):
        """Set the end time of the job to the current time."""
        self.end_time = datetime.now()
        self.status = "Completed"

    def get_duration(self) -> timedelta:
        """Calculate the duration of the job.

        Returns:
            timedelta: The duration of the job. If the job hasn't ended, it returns the duration
                up to the current time.
        """
        if self.start_time is None:
            return timedelta(0)
        if self.end_time is None:
            return datetime.now() - self.start_time
        return self.end_time - self.start_time

    def log_successful_request(self):
        """Increment the count of successful requests."""
        self.successful_requests += 1
        self.total_requests += 1

    def log_failed_request(self):
        """Increment the count of failed requests."""
        self.failed_requests += 1
        self.total_requests += 1

    def log_retried_request(self):
        """Increment the count of retried requests."""
        self.retried_requests += 1
        self.total_requests += 1

    def increment_requests(self):
        """Increment the number of requests in progress."""
        self.requests_in_progress += 1

    def decrement_requests(self):
        """Decrement the number of requests in progress."""
        self.requests_in_progress -= 1

    def get_current_status(self) -> dict[str, Any]:
        """Get the current status of requests.

        Returns:
            dict: A dictionary containing the counts of successful, failed, and retried requests,
                as well as the job duration.
        """
        return {
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "retried_requests": self.retried_requests,
            "duration": str(self.get_duration()),
            "status": self.status,
            "requests_in_progress": self.requests_in_progress,
            "total_requests": self.total_requests,
        }

    def log_status(self, logger: logging.Logger) -> None:
        """Log the current status using the provided logger.

        Args:
            logger (logging.Logger): The logger to use for logging the status.
        """
        current_status = self.get_current_status()
        logger.info(
            (
                "Total Requests: %s, In progress: %s, Successful Requests: %s, "
                "Failed Requests: %s, Retried Requests: %s, Duration: %s, Status: %s"
            ),
            current_status["total_requests"],
            current_status["requests_in_progress"],
            current_status["successful_requests"],
            current_status["failed_requests"],
            current_status["retried_requests"],
            current_status["duration"],
            current_status["status"],
        )


@dataclass
class Config:
    """A class used to hold configuration parameters for the AsyncJSONLProcessor.

    Attributes:
        api_key (str): The API key for the HTTP requests.
        url (str): The URL to send the HTTP requests to.
        encoding (Encoding): The encoding for the HTTP requests.
        requests_rate_limit_requests (float): The maximum number of requests that can be sent
            with in a window. Defaults to 300.
        requests_rate_limit_window (float): The number of seconds to wait between sending requests.
            Defaults to 60.
        tokens_rate_limit (float): The maximum number of tokens that can be used per window of time.
            Defaults to 200000.
        tokens_rate_limit_window (float): The number of seconds to wait between sending tokens.
        request_queue_maxsize (int): The maximum size of the request queue. Defaults to 300.
        result_queue_maxsize (int): The maximum size of the results queue. Defaults to 300.
        failed_queue_maxsize (int): The maximum size of the failed queue. Defaults to 300.
        retry_queue_maxsize (int): The maximum size of the retry queue. Defaults to 300.
        num_workers (int): The number of worker tasks to create. Defaults to 10.
        input_file (str): The name of the input JSONL file. Defaults to "requests.jsonl".
        output_file (str): The name of the output JSONL file. Defaults to "results.jsonl".
        max_retries (int): The maximum number of times to retry a failed request. Defaults to 3.
        retry_delay (float): The delay between retries, in seconds. Defaults to 3.
        logger (Optional[logging.Logger]): The logger to use. Defaults to None.
        logging_interval (float): The number of seconds to wait between logging status.
        failed_queue_timeout (float): The maximum number of seconds to wait for before pulling
            from the failed request.
        result_queue_timeout (float): The maximum number of seconds to wait for before pulling
    """

    api_key: str
    url: str
    encoding: Encoding
    requests_rate_limit_requests: float = 300
    requests_rate_limit_window: float = 60
    tokens_rate_limit: float = 200000
    tokens_rate_limit_window: float = 60
    request_queue_maxsize: int = 300
    result_queue_maxsize: int = 300
    failed_queue_maxsize: int = 300
    retry_queue_maxsize: int = 300
    num_workers: int = 10
    input_file: str = "requests.jsonl"
    output_file: str = "results.jsonl"
    max_retries: int = 3
    retry_delay: float = 3
    logger: Optional[logging.Logger] = None
    logging_interval: float = 60
    failed_queue_timeout: float = 60
    result_queue_timeout: float = 5

    @property
    def failed_file(self) -> str:
        """Generate the failed file name based on the output file."""
        return self.output_file.replace(".jsonl", ".failed.jsonl")

    def validate_file_name(self, file_name: str) -> None:
        """Validate that the given file name is a JSONL file.

        This method checks if the given file name has a .jsonl extension, which indicates
        that it is a JSONL file.
        If the file name does not have a .jsonl extension, it raises a ValueError.

        Args:
            file_name (str): The name of the file to validate.

        Raises:
            ValueError: If the file name does not have a .jsonl extension.
        """
        # Split the file name into the base name and extension.
        _, ext = os.path.splitext(file_name)

        # Check if the extension is .jsonl (case insensitive).
        if ext.lower() != ".jsonl":
            # If the extension is not .jsonl, raise a ValueError.
            raise ValueError(
                (
                    f"The file '{file_name}' is not a JSONL file."
                    "Please provide a valid JSONL file."
                )
            )

    def __post_init__(self):
        # Validate required fields
        if not self.api_key or not isinstance(self.api_key, str):
            raise ValueError("api_key is required and must be a string.")

        if not self.url or not isinstance(self.url, str):
            raise ValueError("url is required and must be a string.")

        parsed_url = urlparse(self.url)
        if not all([parsed_url.scheme, parsed_url.netloc]):
            raise ValueError(f"'{self.url}' is not a valid URL.")

        if not isinstance(self.encoding, Encoding):
            raise ValueError(f"Invalid encoding type: {self.encoding}")

        # Validate non-negative values
        attributes_to_check = [
            "requests_rate_limit_requests",
            "requests_rate_limit_window",
            "tokens_rate_limit",
            "tokens_rate_limit_window",
            "num_workers",
            "max_retries",
            "retry_delay",
            "failed_queue_timeout",
            "logging_interval",
            "result_queue_timeout",
        ]
        for attr in attributes_to_check:
            value = getattr(self, attr)
            if value < 0:
                raise ValueError(f"{attr} cannot be negative: {value}")

        # Validate logger type
        if self.logger is not None and not isinstance(self.logger, logging.Logger):
            raise ValueError(f"Invalid logger type: {type(self.logger)}")

        # Validate file names
        self.validate_file_name(self.input_file)
        self.validate_file_name(self.output_file)
