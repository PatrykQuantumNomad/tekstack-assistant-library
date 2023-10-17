"""
Unit test for the flask logger config.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
import logging
import sys
from unittest.mock import MagicMock, patch

import pytest
from flask import Flask
from pythonjsonlogger import jsonlogger

from src.tekstack_assistant.util.flask_logger_config import FlaskLoggerConfig


@pytest.fixture
def app() -> Flask:
    """Fixture for creating and returning a Flask application."""
    app = Flask(__name__)
    app.config["LOG_LEVEL"] = "DEBUG"
    return app


def test_configure_logging_with_gunicorn(app: Flask) -> None:
    """Test that configure_logging works with gunicorn."""

    # Given
    app.config["LOG_WITH_GUNICORN"] = True
    app.config["LOG_FORMAT_GUNICORN_ERROR"] = "%(asctime)s %(name)s %(levelname)s %(message)s"

    # When
    with patch("sys.stdout", new_callable=MagicMock):
        FlaskLoggerConfig.configure_logging(app)

    # Then
    assert app.logger.level == logging.DEBUG
    assert "gunicorn.error" in [
        handler.name
        for handler in logging.Logger.manager.loggerDict.values()
        if isinstance(handler, logging.Logger)
    ]


def test_configure_logging_without_gunicorn(app: Flask) -> None:
    """Test that configure_logging works without gunicorn."""

    # Given
    app.config["LOG_WITH_GUNICORN"] = False
    app.config["LOG_FORMAT_FLASK"] = "%(asctime)s %(name)s %(levelname)s %(message)s"

    # When
    with patch("sys.stdout", new_callable=MagicMock):
        FlaskLoggerConfig.configure_logging(app)

    # Then
    assert app.logger.level == logging.DEBUG
    assert any(isinstance(handler, logging.StreamHandler) for handler in app.logger.handlers)


def test_configure_common_logging(app: Flask):
    """Test that configure_common_logging works."""

    # Given
    app.config["LOG_WITH_GUNICORN"] = False
    app.config["LOG_FORMAT_COMMON"] = "%(message)s"

    # When
    logger = logging.getLogger("test_configure_common_logging")
    FlaskLoggerConfig.configure_common_logging(app, logger)

    # Then
    assert logger.level == logging.DEBUG

    # Assert there's at least one handler of type StreamHandler
    assert any(isinstance(handler, logging.StreamHandler) for handler in logger.handlers)

    # Find the first StreamHandler and check its settings
    for handler in logger.handlers:
        if isinstance(handler, logging.StreamHandler):
            assert handler.stream == sys.stdout

            # Assert the formatter is set correctly
            formatter = handler.formatter
            assert isinstance(formatter, jsonlogger.JsonFormatter)
            assert formatter._fmt == "%(message)s"
            break
    else:
        pytest.fail("No StreamHandler found")


def test_json_log_structure(app: Flask, capsys: pytest.CaptureFixture) -> None:
    """Test that the logs produced by `configure_common_logging` have the correct JSON structure."""

    # Given
    app.config[
        "LOG_FORMAT_COMMON"
    ] = "%(asctime)s %(filename)s:%(funcName)s:%(lineno)d %(name)s %(levelname)s %(processName)s %(threadName)s %(message)s"

    # When
    logger = logging.getLogger("test_json_log_structure")
    FlaskLoggerConfig.configure_common_logging(app, logger)
    # Generate a log
    logger.info("Test log")

    captured = capsys.readouterr()  # captures stdout and stderr

    # Get the log from the stream
    log_line = captured.out

    # Parse the log as JSON
    log = json.loads(log_line)

    # Assert the log has the expected structure
    assert set(log.keys()) == {
        "asctime",
        "name",
        "levelname",
        "message",
        "funcName",
        "lineno",
        "filename",
        "threadName",
        "processName",
    }


def test_debug_logger():
    """Test that the debug logger works as expected."""
    with patch.object(FlaskLoggerConfig, "common_logger", autospec=True) as mock_logger:
        FlaskLoggerConfig.debug("Test Debug Message")
        mock_logger.debug.assert_called_once_with("Test Debug Message")


def test_warn_logger():
    """Test that the warn logger works as expected."""
    with patch.object(FlaskLoggerConfig, "common_logger", autospec=True) as mock_logger:
        FlaskLoggerConfig.warn("Test Warning Message")
        mock_logger.warning.assert_called_once_with("Test Warning Message")


def test_exception_logger():
    """Test that the exception logger works as expected."""
    with patch.object(FlaskLoggerConfig, "common_logger", autospec=True) as mock_logger:
        with pytest.raises(ValueError) as exception_info:
            try:
                raise ValueError("Test Exception")
            except ValueError as exc:
                FlaskLoggerConfig.exception("Test Exception Message")
                raise exc
        mock_logger.exception.assert_called_once_with("Test Exception Message")
        assert str(exception_info.value) == "Test Exception"
