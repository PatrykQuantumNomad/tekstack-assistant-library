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

from src.openai_utils.job.indexer.vector.jsonl_parser import JSONLVectorParser

# Sample data for testing
VALID_JSONL_DATA = (
    '{"row_id": 1, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the capital of France?","embedding": [0.1, 0.2]}\n'
    '{"row_id": 1, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the capital of France?","embedding": [0.3, 0.4]}'
)
INVALID_JSONL_DATA = '{"embedding": "invalid", "metadata": "invalid"}\n{"embedding": [0.3, 0.4]}'


@pytest.fixture
def valid_jsonl_parser(tmpdir: LocalPath) -> JSONLVectorParser:
    """Fixture for a valid JSONL parser."""
    file_path = tmpdir / "valid.jsonl"
    file_path.write_text(data=VALID_JSONL_DATA, encoding="utf-8")
    return JSONLVectorParser(str(file_path))


@pytest.fixture
def invalid_jsonl_parser(tmpdir: LocalPath) -> JSONLVectorParser:
    """Fixture for an invalid JSONL parser."""
    file_path = tmpdir / "invalid.jsonl"
    file_path.write_text(data=INVALID_JSONL_DATA, encoding="utf-8")
    return JSONLVectorParser(str(file_path))


def test_valid_jsonl_parsing(valid_jsonl_parser: JSONLVectorParser):
    """Test parsing of a valid JSONL file."""
    vectors = valid_jsonl_parser.parse()
    assert len(vectors) == 2
    assert vectors[0].embedding == [0.1, 0.2]
    assert vectors[0].metadata == {"key": "value"}
    assert vectors[1].embedding == [0.3, 0.4]


def test_invalid_jsonl_parsing(invalid_jsonl_parser: JSONLVectorParser):
    """Test parsing of an invalid JSONL file."""
    with pytest.raises(ValidationError):
        invalid_jsonl_parser.parse()


def test_file_not_found():
    """Test error handling for a non-existent file."""
    parser = JSONLVectorParser("non_existent_file.jsonl")
    with pytest.raises(IOError):
        parser.parse()


def test_invalid_json_format(tmpdir: LocalPath):
    """Test error handling for invalid JSON format."""
    file_path = tmpdir / "bad_format.jsonl"
    file_path.write_text("not a json\n")
    parser = JSONLVectorParser(str(file_path))
    with pytest.raises(json.JSONDecodeError):
        parser.parse()
