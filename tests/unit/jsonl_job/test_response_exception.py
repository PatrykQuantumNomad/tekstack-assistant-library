"""
Description: Unit test for the CustomClientResponseError.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import pytest
from aiohttp.client_reqrep import RequestInfo

from src.tekstack_assistant.job.embeddings.job_utils import CustomClientResponseError

# Sample data for testing
sample_request_info = RequestInfo(
    url="http://example.com", method="GET", headers={"Accept": "application/json"}
)
sample_history = "Sample history"
sample_status = 404
sample_message = "Not Found"
sample_headers = {"Content-Type": "application/json"}
sample_response_data = {"error": "Resource not found"}


def test_custom_client_response_error_initialization():
    """Test that the CustomClientResponseError initializes correctly."""
    error = CustomClientResponseError(
        request_info=sample_request_info,
        history=sample_history,
        status=sample_status,
        message=sample_message,
        headers=sample_headers,
        response_data=sample_response_data,
    )

    assert error.request_info == sample_request_info
    assert error.history == sample_history
    assert error.status == sample_status
    assert error.message == sample_message
    assert error.headers == sample_headers
    assert error.response_data == sample_response_data


def test_custom_client_response_error_str():
    """Test the string representation of the error."""
    error = CustomClientResponseError(
        request_info=sample_request_info,
        history=sample_history,
        status=sample_status,
        message=sample_message,
        headers=sample_headers,
        response_data=sample_response_data,
    )

    error_str = str(error)
    assert sample_message in error_str
    assert str(sample_status) in error_str


def test_custom_client_response_error_raise():
    """Test raising the CustomClientResponseError."""
    with pytest.raises(CustomClientResponseError) as exc_info:
        raise CustomClientResponseError(
            request_info=sample_request_info,
            history=sample_history,
            status=sample_status,
            message=sample_message,
            headers=sample_headers,
            response_data=sample_response_data,
        )

    error = exc_info.value
    assert error.status == sample_status
    assert error.message == sample_message


def test_missing_attributes():
    """Test initialization with missing attributes."""
    with pytest.raises(TypeError):
        CustomClientResponseError()


def test_invalid_types():
    """Test initialization with invalid types."""
    with pytest.raises(ValueError):
        CustomClientResponseError(
            request_info=sample_request_info,
            history=sample_history,
            code=100,
            status=200,
            message=sample_message,
            headers=sample_headers,
            response_data=sample_response_data,
        )


def test_empty_values():
    """Test initialization with empty values."""
    error = CustomClientResponseError(
        request_info=RequestInfo(url="", method="", headers={}),
        history="",
        status=0,
        message="",
        headers={},
        response_data={},
    )
    assert error.request_info.url == ""
    assert error.history == ""
    assert error.status == 0
    assert error.message == ""
    assert error.headers == {}
    assert error.response_data == {}


def test_long_strings():
    """Test initialization with very long strings."""
    long_string = "a" * 10**6
    error = CustomClientResponseError(
        request_info=RequestInfo(
            url=long_string, method=long_string, headers={long_string: long_string}
        ),
        history=long_string,
        status=404,
        message=long_string,
        headers={long_string: long_string},
        response_data={long_string: long_string},
    )
    assert error.request_info.url == long_string


def test_special_characters():
    """Test initialization with special characters."""
    special_string = "!@#$%^&*()_+-=[]{}|;:,.<>?/"
    error = CustomClientResponseError(
        request_info=RequestInfo(
            url=special_string, method=special_string, headers={special_string: special_string}
        ),
        history=special_string,
        status=404,
        message=special_string,
        headers={special_string: special_string},
        response_data={special_string: special_string},
    )
    assert error.request_info.url == special_string
