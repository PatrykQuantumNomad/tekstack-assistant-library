"""
Module containing logger configuration for the Flask application.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import logging
import sys
import traceback
from typing import Any

from flask import Flask
from flask.logging import default_handler  # type: ignore
from pythonjsonlogger import jsonlogger
from tenacity import RetryCallState

from .flask_utils import get_config_value


class FlaskLoggerConfig:
    """Logger configuration class."""

    common_logger = logging.getLogger("common_logger")

    @staticmethod
    def configure_logging(app: Flask) -> None:
        """Configure logging for the Flask application.

        This function sets up logging based on the Flask application's configuration. It
        supports logging with gunicorn and without it.

        Args:
            app (Flask): The Flask application instance.
        """

        # Set the log level
        log_level: str = get_config_value(app.config, "LOG_LEVEL", str, "INFO")

        # Remove the default logger configured by Flask
        app.logger.removeHandler(default_handler)  # type: ignore

        if get_config_value(app.config, "LOG_WITH_GUNICORN", bool, False):
            # Configure gunicorn loggers
            gunicorn_error_logger = logging.getLogger("gunicorn.error")
            gunicorn_error_handler = logging.StreamHandler(sys.stdout)
            gunicorn_error_handler.setFormatter(
                jsonlogger.JsonFormatter(
                    get_config_value(app.config, "LOG_FORMAT_GUNICORN_ERROR", str)
                )
            )
            gunicorn_error_logger.handlers = [gunicorn_error_handler]
            gunicorn_error_logger.setLevel(log_level)

            # Configure Flask loggers
            app.logger.handlers = gunicorn_error_logger.handlers
            app.logger.setLevel(gunicorn_error_logger.level)
        else:
            flask_handler = logging.StreamHandler(sys.stdout)
            flask_handler.setFormatter(
                jsonlogger.JsonFormatter(get_config_value(app.config, "LOG_FORMAT_FLASK", str))
            )
            app.logger.handlers = [flask_handler]
            app.logger.setLevel(log_level)

        app.logger.info("Starting the Flask Slack Bot App...")

    @classmethod
    def configure_common_logging(cls, app: Flask, logger: logging.Logger = None) -> None:
        """Configure a common logger for the application.

        This method configures a logger to output to stdout in a specified format.
        The logger level is set based on the application's configuration, with a default
        level of INFO if not specified.

        If a logger is provided, it is configured and used. If no logger is provided,
        the class's common_logger is used instead.

        Args:
            app (Flask): The Flask application instance used to determine
                        the logger's format and level.
            logger (logging.Logger, optional): An optional logger to be configured. If not provided,
            the class's common_logger is used. Defaults to None.

        Returns:
            None
        """
        if logger is None:
            logger = cls.common_logger

        handler = logging.StreamHandler(sys.stdout)

        # Set the log format based on the app config, or use a default if not specified
        formatter = jsonlogger.JsonFormatter(get_config_value(app.config, "LOG_FORMAT_COMMON", str))
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        # Set the log level from app config, default to INFO if not specified
        log_level = get_config_value(app.config, "LOG_LEVEL", str, "INFO")
        logger.setLevel(log_level)

    @classmethod
    def debug(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """Log a debug message if the logger level is set to DEBUG or lower.

        This method logs a message at the DEBUG level. The message is only
        logged if the effective logging level for the common logger is DEBUG
        or lower (e.g., INFO, WARNING, ERROR, CRITICAL).

        Args:
            message (str): The message to be logged.
            args (Any): Additional arguments to be logged.
            kwargs (Any): Additional keyword arguments to be logged.

        Returns:
            None
        """
        if cls.common_logger.isEnabledFor(logging.DEBUG):
            cls.common_logger.debug(message, *args, **kwargs)

    @classmethod
    def warn(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """Log a warn message if the logger level is set to WARNING or lower.

        This method logs a message at the WARNING level. The message is only
        logged if the effective logging level for the common logger is WARNING
        or lower (e.g., INFO, WARNING, ERROR, CRITICAL).

        Args:
            message (str): The message to be logged.
            args (Any): Additional arguments to be logged.
            kwargs (Any): Additional keyword arguments to be logged.

        Returns:
            None
        """
        if cls.common_logger.isEnabledFor(logging.WARNING):
            cls.common_logger.warning(message, *args, **kwargs)

    @classmethod
    def exception(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """Log a error message if the logger level is set to ERROR or lower.
        The method should only be called from an exception handler,
        as it will otherwise not have any exception information to log.

        This method logs a message at the ERROR level. The message is only
        logged if the effective logging level for the common logger is ERROR
        or lower (e.g., INFO, WARNING, ERROR, CRITICAL).

        Args:
            message (str): The message to be logged.
            args (Any): Additional arguments to be logged.
            kwargs (Any): Additional keyword arguments to be logged.

        Returns:
            None
        """
        if cls.common_logger.isEnabledFor(logging.ERROR):
            cls.common_logger.exception(message, *args, **kwargs)

    @classmethod
    def info(cls, message: str, *args: Any, **kwargs: Any) -> None:
        """Log a info message if the logger level is set to INFO or lower.

        This method logs a message at the INFO level. The message is only
        logged if the effective logging level for the common logger is INFO
        or lower (e.g., INFO, WARNING, ERROR, CRITICAL).

        Args:
            message (str): The message to be logged.
            args (Any): Additional arguments to be logged.
            kwargs (Any): Additional keyword arguments to be logged.

        Returns:
            None
        """
        if cls.common_logger.isEnabledFor(logging.INFO):
            cls.common_logger.info(message, *args, **kwargs)

    @staticmethod
    def log_retry_attempt(retry_state: RetryCallState) -> None:
        """Log retry attempt and the exception information."""
        log_msg = f"Retrying for {retry_state.attempt_number} time(s) due to: {str(retry_state.outcome.exception())}"
        exc_info = retry_state.outcome.exception()
        if exc_info:
            log_msg += "\n" + "".join(
                traceback.format_exception(
                    etype=type(exc_info), value=exc_info, tb=exc_info.__traceback__
                )
            )
        FlaskLoggerConfig.debug(log_msg)
