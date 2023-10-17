"""
Description: Unit test for the JSONL job schema.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""


import pytest
from marshmallow import ValidationError

from src.tekstack_assistant.job.embeddings.jsonl_job_schema import (
    RequestJSONLSchema,
    ResponseFailedJSONLSchema,
    ResponseJSONLSchema,
)

# Sample data for testing
valid_request_data = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
}

request_data_missing_field = {
    "row_id": 1,
    "input": "Hello World!",
}

request_data_extra_field = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
    "extra_field": "unexpected",
}

request_data_wrong_type = {
    "row_id": "one",
    "model": "embedding_model",
    "input": "Hello World!",
}

valid_response_data = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
    "embedding": [1.0, 2.0, 3.0],
}

response_data_missing_field = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
}

response_data_extra_field = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
    "embedding": [1.0, 2.0, 3.0],
    "extra_field": "unexpected",
}

response_data_wrong_type = {
    "row_id": "one",
    "model": "embedding_model",
    "input": "Hello World!",
    "embedding": [1.0, 2.0, 3.0],
}

valid_failed_response_data = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
    "error": "Invalid input",
}

failed_response_missing_field = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
}

failed_response_data_extra_field = {
    "row_id": 1,
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
    "error": "Invalid input",
    "extra_field": "unexpected",
}

failed_response_data_wrong_type = {
    "row_id": "one",
    "model": "embedding_model",
    "input": "Hello World!",
    "name": "text.pdf",
    "chunk_id": 1,
    "error": "Invalid input",
}

empty_data = {}


@pytest.fixture
def request_schema() -> RequestJSONLSchema:
    return RequestJSONLSchema()


@pytest.fixture
def response_schema() -> ResponseJSONLSchema:
    return ResponseJSONLSchema()


@pytest.fixture
def failed_response_schema() -> ResponseFailedJSONLSchema:
    return ResponseFailedJSONLSchema()


def test_request_schema_valid(request_schema: RequestJSONLSchema):
    """Test deserialization of valid request data."""
    result = request_schema.load(valid_request_data)
    assert result == valid_request_data


def test_request_schema_missing_field(request_schema: RequestJSONLSchema):
    """Test deserialization with missing required field."""
    with pytest.raises(ValidationError):
        request_schema.load(request_data_missing_field)


def test_request_schema_extra_field(request_schema: RequestJSONLSchema):
    """Test deserialization with extra field not defined in schema."""

    result = request_schema.load(request_data_extra_field)
    assert result == valid_request_data


def test_request_schema_wrong_type(request_schema: RequestJSONLSchema):
    """Test deserialization with wrong field type."""
    with pytest.raises(ValidationError):
        request_schema.load(request_data_wrong_type)


def test_request_schema_empty_data(request_schema: RequestJSONLSchema):
    """Test deserialization with empty data."""
    with pytest.raises(ValidationError):
        request_schema.load(empty_data)


def test_response_schema_valid(response_schema: ResponseJSONLSchema):
    """Test deserialization of valid response data."""
    result = response_schema.load(valid_response_data)
    assert result == valid_response_data


def test_response_schema_missing_field(response_schema: ResponseJSONLSchema):
    """Test deserialization with missing required field."""
    with pytest.raises(ValidationError):
        response_schema.load(response_data_missing_field)


def test_response_schema_extra_field(response_schema: ResponseJSONLSchema):
    """Test deserialization with extra field not defined in schema."""

    result = response_schema.load(response_data_extra_field)
    assert result == valid_response_data


def test_response_schema_wrong_type(response_schema: ResponseJSONLSchema):
    """Test deserialization with wrong field type."""
    with pytest.raises(ValidationError):
        response_schema.load(response_data_wrong_type)


def test_response_schema_empty_data(response_schema: ResponseJSONLSchema):
    """Test deserialization with empty data."""
    with pytest.raises(ValidationError):
        response_schema.load(empty_data)


def test_failed_response_schema_valid(failed_response_schema: ResponseFailedJSONLSchema):
    """Test deserialization of valid failed response data."""
    result = failed_response_schema.load(valid_failed_response_data)
    assert result == valid_failed_response_data


def test_failed_response_schema_missing_field(failed_response_schema: ResponseFailedJSONLSchema):
    """Test deserialization with missing required field."""
    with pytest.raises(ValidationError):
        failed_response_schema.load(failed_response_missing_field)


def test_failed_response_schema_extra_field(failed_response_schema: ResponseFailedJSONLSchema):
    """Test deserialization with extra field not defined in schema."""

    result = failed_response_schema.load(failed_response_data_extra_field)
    assert result == valid_failed_response_data


def test_failed_response_schema_wrong_type(failed_response_schema: ResponseFailedJSONLSchema):
    """Test deserialization with wrong field type."""
    with pytest.raises(ValidationError):
        failed_response_schema.load(failed_response_data_wrong_type)


def test_failed_response_schema_empty_data(failed_response_schema: ResponseFailedJSONLSchema):
    """Test deserialization with empty data."""
    with pytest.raises(ValidationError):
        failed_response_schema.load(empty_data)
