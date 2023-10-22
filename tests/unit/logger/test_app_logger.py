"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the AppLogger class.
"""
import concurrent.futures
import logging
import logging.config

import pytest
from tenacity import RetryCallState, Retrying

from src.tekstack_assistant.util.logger import AppLogger


def test_get_logger():
    """Test logger creation"""

    logger = AppLogger.get_logger()

    assert isinstance(logger, logging.Logger)

    # Test if logger name is correct
    assert logger.name == AppLogger._logger_name

    # Test if logger level is debug
    assert logger.level == logging.DEBUG


def test_changing_log_level():
    """Test changing log level"""

    logger = AppLogger.get_logger()

    assert logger.level == logging.DEBUG

    AppLogger.set_log_level(logging.INFO)

    assert logger.level == logging.INFO


def test_debug_message(caplog: pytest.LogCaptureFixture):
    """Test debug message"""

    AppLogger.set_log_level(logging.DEBUG)

    # Enable capturing of logs
    caplog.set_level(logging.DEBUG)

    # Log a debug message
    AppLogger.debug("Test debug message")

    # Check if the debug message was logged correctly
    assert "Test debug message" in caplog.text


def test_log_retry_attempt(caplog: pytest.LogCaptureFixture):
    """Test retry attempt message"""

    AppLogger.set_log_level(logging.DEBUG)

    msg = "Test exception"

    retry_state = RetryCallState(Retrying(), lambda: None, (), {})

    # Create a Future instance and set an exception on it
    future = concurrent.futures.Future()
    future.set_exception(Exception(msg))
    retry_state.outcome = future

    # Log a retry attempt
    AppLogger.log_retry_attempt(retry_state)

    # Check if the retry attempt was logged correctly
    assert "Retrying for 1 time(s) due to:" in caplog.text
    assert msg in caplog.text


def test_providing_pre_configured_logger():
    """Test providing pre-configured logger using the configure function"""

    # Creating a custom logging configuration
    custom_config = {
        "version": 1,
        "formatters": {
            "default": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "default",
            },
        },
        "loggers": {
            "tekstack_assistant": {
                "handlers": ["console"],
                "level": "DEBUG",
            },
        },
    }

    # Configure AppLogger using the custom configuration
    logging.config.dictConfig(custom_config)

    # Fetch the logger from AppLogger
    logger = AppLogger.get_logger()

    # Assertions to ensure the logger is correctly configured
    assert logger.name == "tekstack_assistant"
    assert logger.level == logging.DEBUG
    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.StreamHandler)
    assert isinstance(logger.handlers[0].formatter, logging.Formatter)
