"""
Description: Unit test for the JSONLVectorParser.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json

import pytest
from _pytest._py.path import LocalPath
from marshmallow import ValidationError

from src.openai_utils.job.embeddings.jsonl_job_schema import ResponseJSONLSchema
from src.openai_utils.job.indexer.vector.jsonl_parser import JSONLVectorParser
from src.openai_utils.model.index import Vector

# Sample data for testing
SAMPLE_JSONL = (
    '{"row_id": 1, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the capital of France?","embedding": [0.1, 0.2]}\n'
    '{"row_id": 1, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the capital of France?","embedding": [0.3, 0.4]}'
)
INVALID_JSONL = (
    '{"row_id": 1, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the capital of France?","embedding": invalid}'
)


@pytest.fixture
def valid_jsonl_file(tmpdir: LocalPath) -> str:
    """Fixture to create a valid JSONL file."""
    file_path = tmpdir / "sample.jsonl"
    file_path.write_text(data=SAMPLE_JSONL, encoding="utf-8")
    return str(file_path)


@pytest.fixture
def invalid_jsonl_file(tmpdir: LocalPath) -> str:
    """Fixture to create an invalid JSONL file."""
    file_path = tmpdir / "invalid.jsonl"
    file_path.write_text(data=INVALID_JSONL, encoding="utf-8")
    return str(file_path)


def test_parse_valid_file(valid_jsonl_file: str):
    """Test parsing a valid JSONL file."""
    parser = JSONLVectorParser(valid_jsonl_file)
    vectors = parser.parse()

    assert len(vectors) == 2
    assert isinstance(vectors[0], Vector)
    assert vectors[0].embedding == [0.1, 0.2]
    expected_metadata = {
        "model": "text-embedding-ada-002",
        "name": "questions.txt",
        "chunk_id": 1,
        "input": "What is the capital of France?",
    }
    assert vectors[0].metadata == expected_metadata


def test_parse_invalid_json(invalid_jsonl_file: str):
    """Test parsing an invalid JSONL file."""
    parser = JSONLVectorParser(invalid_jsonl_file)
    with pytest.raises(json.decoder.JSONDecodeError):
        parser.parse()


def test_validate_data_invalid():
    """Test validating data with an invalid schema."""
    parser = JSONLVectorParser("dummy_path")  # Path won't be used in this test
    with pytest.raises(ValidationError):
        parser._validate_data({"embedding": "invalid", "metadata": {"name": "sample1"}})


def test_validate_data_valid():
    """Test validating data with a valid schema."""
    parser = JSONLVectorParser("dummy_path")  # Path won't be used in this test

    input_data = {
        "row_id": 1,
        "model": "text-embedding-ada-002",
        "name": "questions.txt",
        "chunk_id": 1,
        "input": "What is the capital of France?",
        "embedding": [0.1, 0.2],
    }

    expected_data = {
        "row_id": 1,
        "model": "text-embedding-ada-002",
        "name": "questions.txt",
        "chunk_id": 1,
        "input": "What is the capital of France?",
        "embedding": [0.1, 0.2],
    }

    validated_data = parser._validate_data(input_data)
    assert validated_data == expected_data
