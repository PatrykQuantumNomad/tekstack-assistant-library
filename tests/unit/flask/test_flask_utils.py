"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Testing Flask utils.
"""

import ast
import logging
import re
from typing import Any

import pytest
from _pytest.logging import LogCaptureFixture
from flask import Flask, current_app, json, request

from src.tekstack_assistant.util.flask_logger_config import FlaskLoggerConfig
from src.tekstack_assistant.util.flask_utils import get_config_value, log_error, log_request


def extract_json_from_log(log_string: str) -> dict[str, Any]:
    """
    This function extracts JSON data from the given log string.

    Args:
        log_string (str): The log string.

    Returns:
        dict: The JSON data as a Python dictionary.
    """

    # Find the opening and closing brackets of the JSON object
    match = re.search(r"\{.*\}", log_string)
    if match:
        # Extract the JSON object and load it into a Python dict
        dict_string = match.group()
        dict_data = ast.literal_eval(dict_string)
        return dict_data
    else:
        print("No JSON object found in the log string.")
        return None


def test_get_config_value() -> None:
    """Test the functionality of the `get_config_value` utility function."""

    config: dict[str, Any] = {
        "TEST_SETTING": "test_value",
    }

    # Test that the function retrieves the correct value
    assert get_config_value(config, "TEST_SETTING", str) == "test_value"

    # Test that the function raises a TypeError when the setting is of the wrong type
    with pytest.raises(TypeError):
        get_config_value(config, "TEST_SETTING", int)

    with pytest.raises(KeyError):
        get_config_value(config, "MISSING_KEY", str)


def test_get_config_value_with_default() -> None:
    """Test the get_config_value function with a default value."""
    config: dict[str, Any] = {
        "LOG_LEVEL": "INFO",
    }

    # Test that the function returns the default value when the setting doesn't exist
    assert get_config_value(config, "MISSING_KEY", str, "default") == "default"

    with pytest.raises(TypeError):
        get_config_value(config, "LOG_LEVEL", int, "default")


def test_log_request(caplog: LogCaptureFixture) -> None:
    """Test the functionality of the `log_request` utility function."""
    app = Flask(__name__)
    app.testing = True
    app.logger.setLevel(logging.DEBUG)  # Set logging level to DEBUG

    with app.test_request_context("/some-endpoint", method="POST", data={"key": "value"}):
        log_request(request, current_app)
        logged_dict = extract_json_from_log(caplog.text)
        assert logged_dict["message"] == "request"
        assert logged_dict["url"] == "http://localhost/some-endpoint"
        assert logged_dict["type"] == "application/x-www-form-urlencoded"
        assert logged_dict["method"] == "POST"
        assert logged_dict["args"] == {}
        assert logged_dict["form"] == {"key": "value"}
        assert logged_dict["data"] == "No data"


def test_log_request_json_payload(caplog: LogCaptureFixture) -> None:
    """Test the functionality of the `log_request` utility function."""
    app = Flask(__name__)
    app.testing = True
    app.logger.setLevel(logging.DEBUG)  # Set logging level to DEBUG

    with app.test_request_context(
        "/some-endpoint",
        method="POST",
        data=json.dumps({"key": "value"}),
        headers={"Content-Type": "application/json"},
    ):
        log_request(request, current_app)
        logged_dict = extract_json_from_log(caplog.text)
        assert logged_dict["message"] == "request"
        assert logged_dict["url"] == "http://localhost/some-endpoint"
        assert logged_dict["type"] == "application/json"
        assert logged_dict["method"] == "POST"
        assert logged_dict["args"] == {}
        assert logged_dict["form"] == {}
        assert logged_dict["data"] == {"key": "value"}


def test_log_request_get(caplog: LogCaptureFixture) -> None:
    """Test that the `log_request` function logs GET request details."""
    app = Flask(__name__)
    app.testing = True
    app.logger.setLevel(logging.DEBUG)  # Set logging level to DEBUG

    with app.test_request_context("/?name=test", method="GET"):
        log_request(request, current_app)
        logged_dict = extract_json_from_log(caplog.text)
        assert logged_dict["message"] == "request"
        assert logged_dict["url"] == "http://localhost/?name=test"
        assert logged_dict["type"] is None
        assert logged_dict["method"] == "GET"
        assert logged_dict["args"] == {"name": "test"}
        assert "form" not in logged_dict
        assert "data" not in logged_dict


def test_log_error(caplog: LogCaptureFixture) -> None:
    """Test log_error function"""
    app = Flask(__name__)
    app.logger.setLevel(logging.ERROR)

    with app.test_request_context("/?name=test", headers={"User-Agent": "pytest"}):
        log_error(request, current_app, "Test error message.")

        assert "Test error message." in caplog.text

        logged_dict = extract_json_from_log(caplog.text)
        assert logged_dict["message"] == "request"
        assert logged_dict["type"] is None
        assert logged_dict["method"] == "GET"
        assert logged_dict["url"] == "http://localhost/?name=test"
        assert logged_dict["args"] == {"name": "test"}
        assert logged_dict["error"] == "Test error message."


def test_log_request_with_gunicorn(caplog: LogCaptureFixture) -> None:
    """Test that the `log_request` function logs GET request details."""
    app = Flask(__name__)
    app.testing = True
    app.config["LOG_LEVEL"] = "DEBUG"
    app.config["LOG_WITH_GUNICORN"] = True
    app.config["LOG_FORMAT_GUNICORN_ERROR"] = "%(asctime)s %(name)s %(levelname)s %(message)s"

    FlaskLoggerConfig.configure_logging(app)

    with app.test_request_context("/?name=test", method="GET"):
        log_request(request, current_app)
        logged_dict = extract_json_from_log(caplog.text)
        assert logged_dict["method"] == "GET"
        assert logged_dict["type"] is None
        assert logged_dict["url"] == "http://localhost/?name=test"
        assert logged_dict["args"] == {"name": "test"}
