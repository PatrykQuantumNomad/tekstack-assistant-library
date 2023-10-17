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

from tenacity import Future, RetryCallState


class AppLogger:
    """
    AppLogger class contains methods related to application's logging configuration.

    This class has a class variable for logger name, and a class method
    that retrieves the logger with the specified name and configures it.
    """

    _logger_name = __name__
    logger: Optional[logging.Logger] = None

    _instance = None

    def __new__(cls, *args: Any, **kwargs: Any) -> "AppLogger":
        """To enforce that only one instance of AppLogger exists
        with a specific logger name at any given time,
        we are using the Singleton design pattern.

        Returns:
            AppLogger: The instance of AppLogger.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def set_log_level(cls, log_level: int) -> None:
        """
        Set the log level of the existing logger and its handlers.

        Args:
            log_level (int): The desired log level.

        Returns:
            None
        """
        if cls.logger is not None:
            cls.logger.setLevel(log_level)
            for handler in cls.logger.handlers:
                handler.setLevel(log_level)

    @classmethod
    def get_logger(
        cls, log_level: int = logging.DEBUG, logger: Optional[logging.Logger] = None
    ) -> logging.Logger:
        """
        This method retrieves a logger with given log level and default configuration.
        Or it will set the logger to the provided logger.

        Args:
            log_level (int): The desired log level. Defaults to logging.DEBUG.
            logger (logging.Logger): An optional pre-configured logger.

        Return:
            logging.Logger: Configured logger with the name specified in the class variable.
        """
        if logger is not None:
            cls.logger = logger
        elif cls.logger is None:
            cls.logger = logging.getLogger(cls._logger_name)

            # Remove any existing handlers.
            for item in cls.logger.handlers[:]:
                cls.logger.removeHandler(item)

            # Create new handler, targeting docker logs, sending to the console.
            handler = logging.StreamHandler(sys.stdout)

            # Set the formatter for the handler.
            formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
            handler.setFormatter(formatter)

            # Add console handler to logger
            cls.logger.addHandler(logging.StreamHandler(sys.stdout))

            # Set the log level of the existing logger and its handlers.
            cls.set_log_level(log_level)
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

    @classmethod
    def info(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """
        Logs a info message.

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

        if cls.logger is not None and cls.logger.isEnabledFor(logging.INFO):
            cls.logger.info(message, *args, **kwargs)

    @classmethod
    def warning(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """
        Logs a warning message.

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

        if cls.logger is not None and cls.logger.isEnabledFor(logging.WARNING):
            cls.logger.warning(message, *args, **kwargs)

    @classmethod
    def exception(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """
        Logs a exception message.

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

        if cls.logger is not None and cls.logger.isEnabledFor(logging.ERROR):
            cls.logger.exception(message, *args, **kwargs)

    @classmethod
    def error(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """
        Logs a error message.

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

        if cls.logger is not None and cls.logger.isEnabledFor(logging.ERROR):
            cls.logger.error(message, *args, **kwargs)

    @staticmethod
    def log_retry_attempt(retry_state: RetryCallState) -> None:
        """
        Log retry attempt and the exception information.

        Args:
            retry_state (RetryCallState): The state of the retry attempt.
        """
        # Initializing the log message with the current retry attempt number
        log_msg: str = f"Retrying for {retry_state.attempt_number} "

        # Getting the outcome of the current attempt
        outcome: Future = retry_state.outcome

        # Checking if the outcome of the current attempt is not None
        if outcome is not None:
            # Extracting the exception (if any) from the outcome
            exception: Optional[BaseException] = outcome.exception()  # type: ignore

            # If there was an exception, add its details to the log message
            if exception is not None:
                # Adding the exception details to the log message
                log_msg += f"time(s) due to: {str(exception)}"  # type: ignore

                # Formatting the traceback and adding it to the log message
                log_msg += "\n" + "".join(
                    traceback.format_exception(
                        etype=type(exception),  # type: ignore
                        value=exception,  # type: ignore
                        tb=exception.__traceback__,  # type: ignore
                    )
                )
        # Sending the log message to the logger with a level of debug
        AppLogger.debug(log_msg)
