"""
This module defines a logger configuration for the application.

It defines a class AppLogger which contains a class method `get_logger`
that configures and returns a logger with a name defined as a class variable.

Copyright 2023 Translucent Computing Inc. All rights reserved.
Author: Patryk Golabek
"""
import logging
import sys
import traceback
from typing import Any, Optional

from tenacity import RetryCallState


class AppLogger:
    """
    AppLogger class contains methods related to application's logging configuration.

    This class has a class variable for logger name, and a class method
    that retrieves the logger with the specified name and configures it.
    """

    _logger_name = "AppLogger"  # Class variable for logger name
    logger: Optional[logging.Logger] = None

    @classmethod
    def get_logger(cls) -> logging.Logger:
        """
        This method retrieves a logger with the name specified in the class variable,
        configures it, and returns it.

        The logger is set to the DEBUG level. A console handler is added to the logger,
        which also has the DEBUG level. A formatter is added to the console handler,
        which specifies that each log message should display the time of logging,
        the logger name, the severity level of the message, and the message itself.

        Return:
            logging.Logger: Configured logger with the name specified in the class variable.
        """
        if cls.logger is None:
            cls.logger = logging.getLogger(cls._logger_name)
            cls.logger.setLevel(logging.DEBUG)

            # Create console handler and set level to debug
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)

            # Create formatter
            formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

            # Add formatter to console_handler
            console_handler.setFormatter(formatter)

            # Remove any existing handlers.
            for handler in cls.logger.handlers[:]:
                cls.logger.removeHandler(handler)

            # Add console_handler to logger
            cls.logger.addHandler(console_handler)

        return cls.logger

    @classmethod
    def debug(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """
        Logs a debug message.

        If the logger has not been initialized, it initializes it.

        Args:
            message (str): The message to log.
            *args: Additional arguments to the message.
            **kwargs: Additional keyword arguments to the message.

        Returns:
            None
        """
        if cls.logger is None:
            cls.get_logger()

        if cls.logger is not None and cls.logger.isEnabledFor(logging.DEBUG):
            cls.logger.debug(message, *args, **kwargs)

    @staticmethod
    def log_retry_attempt(retry_state: RetryCallState) -> None:
        """
        Log retry attempt and the exception information.

        Args:
            retry_state (RetryCallState): The state of the retry attempt.
        """
        log_msg = f"Retrying for {retry_state.attempt_number} "

        if retry_state.outcome is not None:
            exception = retry_state.outcome.exception()  # type: ignore
            if exception is not None:
                log_msg += f"time(s) due to: {str(exception)}"  # type: ignore
                log_msg += "\n" + "".join(
                    traceback.format_exception(
                        etype=type(exception),  # type: ignore
                        value=exception,  # type: ignore
                        tb=exception.__traceback__,  # type: ignore
                    )
                )
        AppLogger.debug(log_msg)
