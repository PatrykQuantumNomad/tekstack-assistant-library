"""
Description: Unit test for the FileTextProcessing.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
import os
from typing import Any, Dict, List

import pytest
from _pytest._py.path import LocalPath

from src.tekstack_assistant.job.embeddings.jsonl_job_schema import RequestJSONLSchema
from src.tekstack_assistant.job.text_processing.registry import text_processing_component_registry
from src.tekstack_assistant.job.text_processing.text_chunking_interface import BaseTextChunker
from src.tekstack_assistant.job.text_processing.text_extraction_interface import BaseTextExtractor
from src.tekstack_assistant.job.text_processing.text_processing import FileTextProcessing
from src.tekstack_assistant.job.text_processing.text_processing_output import LocalOutputHandler

# Define original text and chunk size
EXTRACTED_TEXT = "This is a sample text for testing."
CHUNK_SIZE = 10

# Split the original text into expected chunks
EXPECTED_CHUNKS = [
    EXTRACTED_TEXT[i : i + CHUNK_SIZE] for i in range(0, len(EXTRACTED_TEXT), CHUNK_SIZE)
]


# Mock classes for testing
class MockTextExtractor(BaseTextExtractor):
    """Mock class for testing the TextExtractor interface."""

    @property
    def supported_file_types(self) -> List[str]:
        return [".txt"]

    def extract_text(self, file_path: str) -> str:
        return EXTRACTED_TEXT


class MockTextChunker(BaseTextChunker):
    """Mock class for testing the TextChunker interface."""

    def chunk(self, text: str) -> List[str]:
        return [text[i : i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]


# Register the mock components
text_processing_component_registry.register_extractor(
    "text_processing_mock_extractor", MockTextExtractor
)
text_processing_component_registry.register_chunker("text_processing_mock_chunker", MockTextChunker)
text_processing_component_registry.register_output_handler(
    "text_processing_mock_output_handler", LocalOutputHandler
)


@pytest.fixture(scope="function")
def setup_text_processing(tmpdir: LocalPath) -> FileTextProcessing:
    """Set up the FileTextProcessing object for testing."""

    config: Dict[str, Any] = {
        "extractor_name": "text_processing_mock_extractor",
        "extractor_config": {},
        "chunker_name": "text_processing_mock_chunker",
        "chunker_config": {},
        "output_handler_name": "text_processing_mock_output_handler",
        "output_handler_config": {"output_dir": tmpdir.strpath},
        "model": "test_model",
    }

    return FileTextProcessing(config)


def test_extract_and_chunk(setup_text_processing: FileTextProcessing):
    """Test the extract_and_chunk method of the FileTextProcessing object."""

    # Given a sample file path
    sample_file_path = "sample_file.txt"

    # When the extract_and_chunk method is called
    chunk_data_generator = setup_text_processing.extract_and_chunk(sample_file_path)

    # Convert the generator to a list for easier processing
    chunk_data_list = list(chunk_data_generator)

    # Then the returned data should match the expected chunked data
    assert len(chunk_data_list) == len(EXPECTED_CHUNKS)  # Assert the number of chunks

    for idx, data in enumerate(chunk_data_list):
        assert data["model"] == "test_model"
        assert data["name"] == "sample_file.txt"
        assert data["input"] == EXPECTED_CHUNKS[idx]


def test_save_chunk_data(setup_text_processing: FileTextProcessing):
    """Test the save_chunk_data method of the FileTextProcessing object."""

    # Given a sample chunk data
    chunk_data_list = [
        {
            "row_id": idx + 1,
            "model": "test_model",
            "input": chunk,
            "name": "sample_file.txt",
            "chunk_id": idx + 1,
        }
        for idx, chunk in enumerate(EXPECTED_CHUNKS)
    ]

    # When the save_chunk_data method is called for each chunk
    for chunk_data in chunk_data_list:
        setup_text_processing.save_chunk_data(chunk_data)

    # Then the output file should be created
    assert os.path.exists(setup_text_processing.output_handler.current_file)

    # And the content of the output file should match the expected chunked data
    with open(setup_text_processing.output_handler.current_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

        # Assert the number of chunks
        assert len(lines) == len(EXPECTED_CHUNKS)

        # Assert schema validation and content for each line
        schema = RequestJSONLSchema()
        for idx, line in enumerate(lines):
            data = json.loads(line.strip())
            # Validate against schema
            result = schema.load(data)
            assert result["model"] == "test_model"
            assert result["name"] == "sample_file.txt"
            assert result["input"] == EXPECTED_CHUNKS[idx]


def test_process(setup_text_processing: FileTextProcessing):
    """Test the process method of the FileTextProcessing object."""

    # Given a sample file path
    sample_file_path = "sample_file.txt"

    # When the process method is called
    setup_text_processing.process(sample_file_path)

    # Then the output file should be created
    assert os.path.exists(setup_text_processing.output_handler.current_file)

    # And the content of the output file should match the expected chunked data
    with open(setup_text_processing.output_handler.current_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

        # Assert the number of chunks
        assert len(lines) == len(EXPECTED_CHUNKS)

        # Assert schema validation and content for each line
        schema = RequestJSONLSchema()
        for idx, line in enumerate(lines):
            data = json.loads(line.strip())
            # Validate against schema
            result = schema.load(data)
            assert result["model"] == "test_model"
            assert result["name"] == "sample_file.txt"
            assert result["input"] == EXPECTED_CHUNKS[idx]


def test_process_directory(setup_text_processing: FileTextProcessing, tmpdir: LocalPath):
    """Test the process_directory method of the FileTextProcessing object."""

    # Create mock PDF files in the directory
    filenames = []
    for i in range(3):
        filename = f"sample_{i}.txt"
        filenames.append(filename)
        file_path = tmpdir.join(filename)
        with open(file_path, "w") as f:
            f.write(EXTRACTED_TEXT)

    # Call the process_directory method
    setup_text_processing.process_directory(tmpdir.strpath)

    # Check if the output files are created
    output_files = [
        f
        for f in os.listdir(setup_text_processing.output_handler.output_dir)
        if f.endswith(".jsonl")
    ]
    assert len(output_files) == 1

    # Validate the content of the output file
    output_file_path = os.path.join(
        setup_text_processing.output_handler.output_dir, output_files[0]
    )
    with open(output_file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        assert len(lines) == 3 * len(EXPECTED_CHUNKS)

        # Assert schema validation and content for each line
        schema = RequestJSONLSchema()
        for idx, line in enumerate(lines):
            data = json.loads(line.strip())
            # Validate against schema
            result = schema.load(data)
            assert result["model"] == "test_model"
            assert result["input"] == EXPECTED_CHUNKS[idx % len(EXPECTED_CHUNKS)]
            assert result["name"] == filenames[idx // len(EXPECTED_CHUNKS)]
