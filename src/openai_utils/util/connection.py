"""
This module defines a configurable retry decorator for the application.

The decorator is used to automatically retry a function or method when an exception occurs.
The retry strategy includes:
- re-raising the last exception if all retry attempts fail
- waiting for an exponentially increasing amount of time between retries
- stopping after a maximum number of attempts
- only retrying if the exception is not an InvalidRequestError

The decorator also logs the retry attempt and exception information using the AppLogger.

The number of maximum attempts can be configured via an environment variable, which allows
for easy configuration changes in different environments (e.g., development, testing, production).

Copyright 2023 Translucent Computing Inc. All rights reserved.
Author: Patryk Golabek
"""
import os
from typing import Any, Callable

from openai import InvalidRequestError
from tenacity import retry, retry_if_not_exception_type, stop_after_attempt, wait_random_exponential

from .logger import AppLogger


def retry_configurable() -> Callable[..., Any]:
    """This function returns a retry decorator with a configuration that depends on the
    MAX_ATTEMPTS environment variable.
    The decorator will automatically retry the decorated function or method when an exception occurs,
    with the following strategy:
    - re-raise the last exception if all retry attempts fail
    - wait for an exponentially increasing amount of time between retries
    - stop after a maximum number of attempts
    - only retry if the exception is not an InvalidRequestError
    The decorator also logs the retry attempt and exception information using the AppLogger.
    The MAX_ATTEMPTS environment variable determines the maximum number of retry attempts.
    If MAX_ATTEMPTS is not set, the default value is 6.

    Returns:
        tenacity.retry: A retry decorator with a configuration that depends on the MAX_ATTEMPTS
        environment variable.
    """
    max_attempts = int(os.environ.get("MAX_ATTEMPTS", 6))
    return retry(
        reraise=True,
        wait=wait_random_exponential(min=1, max=5),
        stop=stop_after_attempt(max_attempts),
        retry=retry_if_not_exception_type(InvalidRequestError),
        after=AppLogger.log_retry_attempt,
    )
