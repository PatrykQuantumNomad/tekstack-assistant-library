"""
Unit tests for the VectorIndexer class.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import List
from unittest.mock import patch

import pytest
from openai_utils.model.index import BaseIndex, Vector

from src.openai_utils.job.indexer.parser_interface import BaseFileParser
from src.openai_utils.job.indexer.vector.indexer import BaseVectorDatabase, VectorIndexer

TEST_VECTORS = [Vector("1", [0.1, 0.2], {}), Vector("2", [0.3, 0.4], {})]


# Mock classes for testing
class MockParser(BaseFileParser):
    """Mock file parser class for testing"""

    def parse(self) -> List[BaseIndex]:
        return TEST_VECTORS


class MockDatabase(BaseVectorDatabase):
    """Mock vector database class for testing"""

    def setup(self) -> None:
        pass

    def add_vector(self, vector: Vector) -> None:
        pass

    def add_vectors(self, vectors: List[Vector]) -> None:
        pass

    def search_vector(self, text: str) -> List[Vector]:
        return []


@pytest.fixture
def mock_parser() -> BaseFileParser:
    """Mock file parser fixture"""
    return MockParser()


@pytest.fixture
def mock_database() -> BaseVectorDatabase:
    """Mock vector database class fixture"""
    return MockDatabase()


def test_vector_indexer_initialization(
    mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that the VectorIndexer initializes correctly."""
    # Arrange & Act
    indexer = VectorIndexer(mock_parser, mock_database)

    # Assert
    assert indexer.parser == mock_parser
    assert indexer.database == mock_database


@patch.object(MockDatabase, "add_vectors")
@patch.object(MockDatabase, "setup")
def test_vector_indexer_index_empty_data(
    mock_add_vectors, mock_setup, mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that the index method handles empty data correctly."""
    # Arrange
    with patch.object(mock_parser, "parse", return_value=[]):
        indexer = VectorIndexer(mock_parser, mock_database)

        # Act
        indexer.index()

        # Assert
        assert not mock_setup.called
        assert not mock_add_vectors.called


@patch.object(MockDatabase, "add_vectors")
@patch.object(MockDatabase, "setup")
def test_vector_indexer_index(
    mock_add_vectors, mock_setup, mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that the index method of the vector indexer works correctly"""
    # Arrange
    indexer = VectorIndexer(mock_parser, mock_database)

    # Act
    indexer.index()

    # Assert
    assert mock_setup.call_count == 1
    assert mock_add_vectors.call_count == 1
    assert mock_database.add_vectors.call_args_list[0][0][0] == TEST_VECTORS


def test_vector_indexer_database_setup_exception(
    mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that an exception from the database is handled correctly."""
    # Arrange
    with patch.object(mock_database, "setup", side_effect=Exception("Database error")):
        indexer = VectorIndexer(mock_parser, mock_database)

        # Act & Assert
        with pytest.raises(Exception, match="Database error"):
            indexer.index()


def test_vector_indexer_database_exception(
    mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that an exception from the database is handled correctly."""
    # Arrange
    with patch.object(mock_database, "add_vectors", side_effect=Exception("Database error")):
        indexer = VectorIndexer(mock_parser, mock_database)

        # Act & Assert
        with pytest.raises(Exception, match="Database error"):
            indexer.index()


def test_vector_indexer_index_exception(
    mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that an exception is raised when indexing fails"""
    # Arrange
    with patch.object(mock_parser, "parse", side_effect=Exception("Test exception")):
        indexer = VectorIndexer(mock_parser, mock_database)

        # Act & Assert
        with pytest.raises(Exception, match="Test exception"):
            indexer.index()
