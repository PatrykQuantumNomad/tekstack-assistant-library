"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the custom exceptions.
"""

from src.tekstack_assistant.exception.custom_exceptions import (
    Error,
    InvalidChatCompletionError,
    InvalidCompletionError,
)


def test_base_error():
    """Test the base Error class with default description."""

    try:
        raise Error()
    except Error as exc:
        assert str(exc) == ""
        assert exc.description == "An unexpected error occurred."


def test_base_error_with_description():
    """Test the base Error class with a custom description."""

    try:
        raise Error(description="A custom error occurred.")
    except Error as exc:
        assert str(exc) == ""
        assert exc.description == "A custom error occurred."


def test_invalid_chat_completion_error():
    """Test the InvalidChatCompletionError class."""

    try:
        raise InvalidChatCompletionError()
    except InvalidChatCompletionError as e:
        assert str(e) == ""
        assert e.description == "An unexpected error occurred."


def test_invalid_chat_completion_error_with_description():
    """Test the InvalidChatCompletionError class with a custom description."""

    try:
        raise InvalidChatCompletionError(description="Invalid chat completion.")
    except InvalidChatCompletionError as exc:
        assert str(exc) == ""
        assert exc.description == "Invalid chat completion."


def test_invalid_completion_error():
    """Test the InvalidCompletionError class."""

    try:
        raise InvalidCompletionError()
    except InvalidCompletionError as exc:
        assert str(exc) == ""
        assert exc.description == "An unexpected error occurred."


def test_invalid_completion_error_with_description():
    """Test the InvalidCompletionError class with a custom description."""

    try:
        raise InvalidCompletionError(description="Invalid completion.")
    except InvalidCompletionError as exc:
        assert str(exc) == ""
        assert exc.description == "Invalid completion."
