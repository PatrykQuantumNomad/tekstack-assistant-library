"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the AppLogger class.
"""
import concurrent.futures
import logging

import pytest
from tenacity import RetryCallState, Retrying

from src.tekstack_assistant.util.logger import AppLogger


def test_singleton():
    """Test if the singleton instance is unique"""
    logger1 = AppLogger.get_logger()
    logger2 = AppLogger.get_logger()

    assert logger1 is logger2, "Singleton instance is not unique"

    logger1.debug("Testing message 1")
    logger2.debug("Testing message 2")


def test_singleton_pattern():
    """Test singleton pattern"""
    # Create two instances of the AppLogger class
    instance1 = AppLogger()
    instance2 = AppLogger()

    # Check that both instances are the same object (i.e., the same instance)
    assert instance1 is instance2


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
    """Test providing pre-configured logger"""

    logger_pre_conf = logging.getLogger(name="test_logger")

    logger = AppLogger.get_logger(logger=logger_pre_conf)

    assert logger.name == logger_pre_conf.name
