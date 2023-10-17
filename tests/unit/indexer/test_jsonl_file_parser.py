"""
Description: Unit test for the JSONLVectorParser.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
from typing import List

import pytest
from _pytest._py.path import LocalPath
from marshmallow import ValidationError

from src.tekstack_assistant.job.embeddings.jsonl_job_schema import ResponseJSONLSchema
from src.tekstack_assistant.job.indexer.vector.jsonl_parser import JSONLVectorParser
from src.tekstack_assistant.model.index import Vector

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

MULTIPLE_CHUNKS_JSONL = (
    '{"row_id": 1, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the capital of France?","embedding": [0.1, 0.2]}\n'
    '{"row_id": 2, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the currency of Japan?","embedding": [0.3, 0.4]}\n'
    '{"row_id": 3, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "Who wrote Romeo and Juliet?","embedding": [0.5, 0.6]}\n'
    '{"row_id": 4, "model": "text-embedding-ada-002","name": "questions.txt", "chunk_id": 1,'
    '"input": "What is the largest planet?","embedding": [0.7, 0.8]}'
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


@pytest.fixture
def empty_jsonl_file(tmpdir: LocalPath) -> str:
    """Fixture to create an empty JSONL file."""
    file_path = tmpdir / "empty.jsonl"
    file_path.write_text(data="", encoding="utf-8")
    return str(file_path)


@pytest.fixture
def multiple_chunks_jsonl_file(tmpdir: LocalPath) -> str:
    """Fixture to create a JSONL file with enough data for multiple chunks."""
    file_path = tmpdir / "multiple_chunks.jsonl"
    file_path.write_text(data=MULTIPLE_CHUNKS_JSONL, encoding="utf-8")
    return str(file_path)


@pytest.mark.asyncio
async def test_parse_valid_file(valid_jsonl_file: str):
    """Test parsing a valid JSONL file."""

    parser = JSONLVectorParser(valid_jsonl_file, 2)
    chunks: List[List[Vector]] = [vec async for vec in parser.parse()]

    assert isinstance(chunks, list)

    assert len(chunks) == 1

    vectors = chunks[0]

    assert isinstance(vectors, list)

    assert len(vectors) == 2

    assert isinstance(vectors[0], Vector)

    vector = vectors[0]

    assert vector.embedding == [0.1, 0.2]
    expected_metadata = {
        "model": "text-embedding-ada-002",
        "name": "questions.txt",
        "chunk_id": 1,
        "input": "What is the capital of France?",
    }
    assert vector.metadata == expected_metadata


@pytest.mark.asyncio
async def test_parse_invalid_json(invalid_jsonl_file: str):
    """Test parsing an invalid JSONL file."""
    parser = JSONLVectorParser(invalid_jsonl_file)
    with pytest.raises(json.decoder.JSONDecodeError):
        [vec async for vec in parser.parse()]


@pytest.mark.asyncio
async def test_validate_data_invalid():
    """Test validating data with an invalid schema."""
    parser = JSONLVectorParser("dummy_path")  # Path won't be used in this test
    with pytest.raises(ValidationError):
        await parser._validate_data({"embedding": "invalid", "metadata": {"name": "sample1"}})


@pytest.mark.asyncio
async def test_validate_data_valid():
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

    validated_data = await parser._validate_data(input_data)
    assert validated_data == expected_data


@pytest.mark.asyncio
async def test_parse_empty_file(empty_jsonl_file: str):
    """Test parsing an empty JSONL file."""
    parser = JSONLVectorParser(empty_jsonl_file, 2)
    chunks: List[List[Vector]] = [vec async for vec in parser.parse()]
    assert len(chunks) == 0


@pytest.mark.asyncio
async def test_large_chunk_size(valid_jsonl_file: str):
    """Test parsing a valid JSONL file with a chunk size larger than file's vectors count."""
    parser = JSONLVectorParser(valid_jsonl_file, 10)
    chunks: List[List[Vector]] = [vec async for vec in parser.parse()]
    assert len(chunks) == 1
    assert len(chunks[0]) == 2


@pytest.mark.asyncio
async def test_parse_multiple_chunks(multiple_chunks_jsonl_file: str):
    """Test parsing a JSONL file with multiple chunks."""

    parser = JSONLVectorParser(multiple_chunks_jsonl_file, 2)
    chunks: List[List[Vector]] = [vec async for vec in parser.parse()]

    assert isinstance(chunks, list)
    assert len(chunks) == 2  # We have 4 vectors, with chunk size of 2, hence 2 chunks

    # Test the first chunk
    vectors_first_chunk = chunks[0]
    assert len(vectors_first_chunk) == 2
    assert vectors_first_chunk[0].embedding == [0.1, 0.2]
    assert vectors_first_chunk[1].embedding == [0.3, 0.4]

    # Test the second chunk
    vectors_second_chunk = chunks[1]
    assert len(vectors_second_chunk) == 2
    assert vectors_second_chunk[0].embedding == [0.5, 0.6]
    assert vectors_second_chunk[1].embedding == [0.7, 0.8]
