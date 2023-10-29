"""
Unit test for the text processing component registry.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import List

import pytest

from src.tekstack_assistant.job.text_processing.registry import TextProcessingComponentRegistry
from src.tekstack_assistant.job.text_processing.text_chunking_interface import BaseTextChunker
from src.tekstack_assistant.job.text_processing.text_extraction_interface import BaseTextExtractor
from src.tekstack_assistant.job.text_processing.text_processing_output_interface import (
    BaseOutputHandler,
)


# Mock classes for testing
class MockTextExtractor(BaseTextExtractor):
    """Mock class for testing the BaseTextExtractor class."""

    @property
    def supported_file_types(self) -> List[str]:
        return []

    def extract_text(self, file_path: str) -> str:
        pass


class MockTextChunker(BaseTextChunker):
    """Mock class for testing the BaseTextChunker class."""

    def chunk(self, text: str):
        pass


class MockOutputHandler(BaseOutputHandler):
    """Mock class for testing the BaseOutputHandler class."""

    def save(self, data):
        pass

    def generate_unique_filename(self, prefix=""):
        pass


@pytest.fixture
def registry() -> TextProcessingComponentRegistry:
    """Fixture for testing the TextProcessingComponentRegistry class."""
    return TextProcessingComponentRegistry()


def test_register_extractor(registry: TextProcessingComponentRegistry):
    """Test the register_extractor method of the TextProcessingComponentRegistry class."""
    registry.register_extractor("mock_extractor", MockTextExtractor)
    assert "mock_extractor" in registry._extractors


def test_register_chunker(registry: TextProcessingComponentRegistry):
    """Test the register_chunker method of the TextProcessingComponentRegistry class."""
    registry.register_chunker("mock_chunker", MockTextChunker)
    assert "mock_chunker" in registry._chunkers


def test_register_output_handler(registry: TextProcessingComponentRegistry):
    """Test the register_output_handler method of the TextProcessingComponentRegistry class."""
    registry.register_output_handler("mock_output_handler", MockOutputHandler)
    assert "mock_output_handler" in registry._output_handlers


def test_get_extractor(registry: TextProcessingComponentRegistry):
    """Test the get_extractor method of the TextProcessingComponentRegistry class."""
    registry.register_extractor("mock_extractor", MockTextExtractor)
    extractor_instance = registry.get_extractor("mock_extractor", {})
    assert isinstance(extractor_instance, MockTextExtractor)


def test_get_chunker(registry: TextProcessingComponentRegistry):
    """Test the get_chunker method of the TextProcessingComponentRegistry class."""
    registry.register_chunker("mock_chunker", MockTextChunker)
    chunker_instance = registry.get_chunker("mock_chunker", {})
    assert isinstance(chunker_instance, MockTextChunker)


def test_get_output_handler(registry: TextProcessingComponentRegistry):
    """Test the get_output_handler method of the TextProcessingComponentRegistry class."""
    registry.register_output_handler("mock_output_handler", MockOutputHandler)
    output_handler_instance = registry.get_output_handler("mock_output_handler", {})
    assert isinstance(output_handler_instance, MockOutputHandler)


def test_invalid_component_registration(registry: TextProcessingComponentRegistry):
    """Test the invalid_component_registration method of the TextProcessingComponentRegistry class."""
    with pytest.raises(ValueError):
        registry.register_extractor("invalid_extractor", MockTextChunker)


def test_nonexistent_extractor_retrieval(registry: TextProcessingComponentRegistry):
    """Test the nonexistent_extractor_retrieval method of the TextProcessingComponentRegistry class."""
    with pytest.raises(ValueError):
        registry.get_extractor("nonexistent_extractor", {})


def test_nonexistent_chunker_retrieval(registry: TextProcessingComponentRegistry):
    """Test the nonexistent_chunker_retrieval method of the TextProcessingComponentRegistry class."""
    with pytest.raises(ValueError):
        registry.get_chunker("nonexistent_chunker", {})


def test_nonexistent_output_handler_retrieval(registry: TextProcessingComponentRegistry):
    """Test the nonexistent_output_handler_retrieval method of the TextProcessingComponentRegistry class."""
    with pytest.raises(ValueError):
        registry.get_output_handler("nonexistent_output_handler", {})
