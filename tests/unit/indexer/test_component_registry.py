"""
Unit tests for the IndexerComponentRegistry class.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import List

import pytest

from src.tekstack_assistant.job.indexer.parser_interface import BaseFileParser
from src.tekstack_assistant.job.indexer.registry import IndexerComponentRegistry
from src.tekstack_assistant.model.index import BaseIndex


# Mock classes for testing
class MockIndex(BaseFileParser):
    """Mock file parser class for testing"""

    def parse(self) -> List[BaseIndex]:
        """Mock parse method"""
        return []


@pytest.fixture
def registry() -> IndexerComponentRegistry:
    """Fixture for the IndexerComponentRegistry singleton instance."""
    return IndexerComponentRegistry()


def test_singleton_behavior(registry: IndexerComponentRegistry):
    """Test that the IndexerComponentRegistry behaves as a singleton."""
    another_instance = IndexerComponentRegistry()
    assert registry is another_instance


def test_register_file_parser(registry: IndexerComponentRegistry):
    """Test that a file parser can be registered."""
    registry.register_file_parser("mock_parser", MockIndex)
    assert "mock_parser" in registry._file_parser


def test_get_file_parser(registry: IndexerComponentRegistry):
    """Test that a registered file parser can be retrieved."""
    registry.register_file_parser("mock_parser", MockIndex)
    parser_instance = registry.get_file_parser("mock_parser", {})
    assert isinstance(parser_instance, MockIndex)


def test_get_file_parser_not_found(registry: IndexerComponentRegistry):
    """Test that an error is raised when trying to get an unregistered parser."""
    with pytest.raises(ValueError, match="No file parser registered with name: not_registered"):
        registry.get_file_parser("not_registered", {})


def test_validate_component_valid(registry: IndexerComponentRegistry):
    """Test that a valid component is correctly validated."""
    # This should not raise any exception
    registry._validate_component("mock_parser", MockIndex, BaseFileParser)


def test_validate_component_invalid(registry: IndexerComponentRegistry):
    """Test that an invalid component raises a ValueError."""

    class InvalidComponent:
        """Mock invalid component class for testing"""

        pass

    with pytest.raises(
        ValueError, match="Component invalid is not a valid subclass of BaseFileParser"
    ):
        registry._validate_component("invalid", InvalidComponent, BaseFileParser)
