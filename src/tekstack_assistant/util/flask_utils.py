"""
Utils functions to support Flask.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import logging
from typing import Any, Dict, Optional, Type, TypeVar

from flask import Flask, Request
from werkzeug.local import LocalProxy

T = TypeVar("T")


def get_config_value(
    config: Dict[str, T], name: str, type_: Type[T], default: Optional[T] = None
) -> T:
    """Retrieve a configuration value from the Flask app's configuration.

    The function retrieves the configuration value with the given name,
    and ensures that it is of the expected type. If the configuration
    value does not exist, it returns the provided default value. If no
    default value is provided, a KeyError is raised.

    Args:
        config (Dict[str, T]): The Flask application's configuration dictionary.
        name (str): The name of the configuration value.
        type_ (Type[T]): The expected type of the configuration value.
        default (Optional[T]): The default value to return if the configuration
        value does not exist.

    Returns:
        T: The configuration value, which is of the expected type.

    Raises:
        KeyError: If the configuration value does not exist and no default value is provided.
        TypeError: If the actual type of the configuration value is not the expected type.

    """
    if name not in config:
        if default is None:
            raise KeyError(f'Configuration value "{name}" does not exist.')
        return default

    value = config[name]

    if not isinstance(value, type_):
        raise TypeError(
            f'Config value "{name}" must be'
            f'of type "{type_.__name__}", not "{type(value).__name__}".'
        )
    return value


def log_request(request: LocalProxy[Request], app: LocalProxy[Flask]) -> None:
    """Log the request if the logging level is DEBUG.

    This function logs the incoming request if the current application's
    logger is set to DEBUG level. The log entry includes the data payload
    of the request as text.

    Args:
        request (LocalProxy[Request]): The incoming request to log.
        app (LocalProxy[Flask]): The current Flask application instance.
    """
    assert isinstance(app, Flask)
    assert isinstance(request, Request)
    if app.logger.getEffectiveLevel() <= logging.DEBUG:  # type: ignore
        log_data: dict[str, Any] = {
            "message": "request",
            "type": request.content_type,
            "method": request.method,
            "url": request.url,
            "headers": dict(request.headers),
            "args": request.args.to_dict(),
        }
        if request.method in ["POST", "PUT", "PATCH"]:
            log_data["form"] = request.form.to_dict()  # log form data
            if request.content_type == "application/json":
                log_data["data"] = request.get_json(force=True, silent=True) or "No data"
            else:
                log_data["data"] = request.get_data(as_text=True) or "No data"
        app.logger.debug(log_data)  # type: ignore


def log_error(request: LocalProxy[Request], app: LocalProxy[Flask], error_message: str) -> None:
    """Log the error message if the logging level is ERROR or above.
    For each error message, log the HTTP request method, headers, URL, and args.

    Args:
        request (LocalProxy[Request]): The Flask request object.
        app (LocalProxy[Flask]): The Flask current application instance.
        error_message (str): The error message to be logged.
    """
    assert isinstance(app, Flask)
    assert isinstance(request, Request)
    if app.logger.getEffectiveLevel() <= logging.ERROR:
        log_data: dict[str, Any] = {
            "message": "request",
            "type": request.content_type,
            "method": request.method,
            "url": request.url,
            "headers": dict(request.headers),
            "args": request.args.to_dict(),
            "error": error_message,
        }
        app.logger.error(log_data)
