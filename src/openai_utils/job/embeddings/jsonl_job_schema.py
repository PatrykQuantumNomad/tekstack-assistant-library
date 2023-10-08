"""
Schema for validating and deserializing JSONL requests for the JSONL processing job.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from marshmallow import EXCLUDE, Schema, fields


class RequestJSONLSchema(Schema):
    """
    Schema for validating JSONL requests.

    This schema is used to validate and deserialize JSONL requests that represent
    chunks of data, typically from a file. Each request has a unique `row_id`, a `model`
    it pertains to, an `input` string, a `name` representing the parent (e.g., the file name),
    and a `chunk_id` indicating the specific chunk or part of the parent.

    Attributes:
        row_id (Int): A unique identifier for the request. Required.
        model (Str): The model associated with the request. Required.
        input (Str): The input string for the request. Required.
        name (Str): The name representing the parent of the chunk, typically a file name. Required.
        chunk_id (Int): An identifier for the specific chunk or part of the parent. Required.

    Example:
        {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of France?",
            "name": "questions.txt",
            "chunk_id": 0
        }

    Note:
        Any unknown fields encountered during deserialization will be excluded.
    """

    row_id = fields.Int(required=True)
    model = fields.Str(required=True)
    input = fields.Str(required=True)
    name = fields.Str(required=True)
    chunk_id = fields.Int(required=True)

    class Meta:  # type: ignore
        """Exclude unknown fields during deserialization."""

        unknown = EXCLUDE


class ResponseJSONLSchema(Schema):
    """
    Schema for validating JSONL responses.

    This schema is used to validate and deserialize JSONL responses that represent
    processed chunks of data, typically from a file. Each response has a unique `row_id`,
    a `model` it pertains to, an `input` string, a `name` representing the parent
    (e.g., the file name), a `chunk_id` indicating the specific chunk or part of
    the parent, and an `embedding` which is a list of floats representing the processed data.

    Attributes:
        row_id (fields.Int): A unique identifier for the response. Required.
        model (fields.Str): The model associated with the response. Required.
        input (fields.Str): The input string for the response. Required.
        name (fields.Str): The name representing the parent of the chunk, typically a file name.
                    Required.
        chunk_id (fields.Int): An identifier for the specific chunk or part of the parent. Required.
        embedding (fields.List): A list of floats representing the processed data. Required.

    Example:
        {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of France?",
            "name": "questions.txt",
            "chunk_id": 0,
            "embedding": [0.123, 0.456, ...]
        }

    Note:
        Any unknown fields encountered during deserialization will be excluded.
    """

    row_id = fields.Int(required=True)
    model = fields.Str(required=True)
    input = fields.Str(required=True)
    name = fields.Str(required=True)
    chunk_id = fields.Int(required=True)
    embedding = fields.List(fields.Float(), required=True)

    class Meta:  # type: ignore
        """Exclude unknown fields during deserialization."""

        unknown = EXCLUDE


class ResponseFailedJSONLSchema(Schema):
    """
    Schema for validating JSONL responses that have encountered errors.

    This schema is used to validate and deserialize JSONL responses that represent
    chunks of data which failed during processing, typically from a file. Each failed response
    has a unique `row_id`, a `model` it pertains to, an `input` string, a `name` representing
    the parent (e.g., the file name), a `chunk_id` indicating the specific chunk or part of the
    parent, and an `error` string detailing the reason for the failure.

    Attributes:
        row_id (fields.Int): A unique identifier for the failed response. Required.
        model (fields.Str): The model associated with the failed response. Required.
        input (fields.Str): The input string for the failed response. Required.
        name (fields.Str): The name representing the parent of the chunk, typically a file name.
            Required.
        chunk_id (fields.Int): An identifier for the specific chunk or part of the parent. Required.
        error (fields.Str): A string detailing the reason for the failure. Required.

    Example:
        {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of France?",
            "name": "questions.txt",
            "chunk_id": 0,
            "error": "Model not found."
        }

    Note:
        Any unknown fields encountered during deserialization will be excluded.
    """

    row_id = fields.Int(required=True)
    model = fields.Str(required=True)
    input = fields.Str(required=True)
    name = fields.Str(required=True)
    chunk_id = fields.Int(required=True)
    error = fields.Str(required=True)

    class Meta:  # type: ignore
        """Exclude unknown fields during deserialization."""

        unknown = EXCLUDE
