"""
Unit tests for the VectorIndexer class.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio
import logging
from typing import AsyncGenerator, List
from unittest.mock import MagicMock, patch

import pytest
from pytest import LogCaptureFixture

from src.tekstack_assistant.exception.custom_exceptions import IndexingError
from src.tekstack_assistant.job.indexer.parser_interface import BaseFileParser
from src.tekstack_assistant.job.indexer.vector.indexer import BaseVectorDatabase, VectorIndexer
from tekstack_assistant.model.index import BaseIndex, Vector

TEST_VECTORS = [Vector("1", [0.1, 0.2], {}), Vector("2", [0.3, 0.4], {})]


# Mock classes for testing
class MockParser(BaseFileParser):
    """Mock file parser class for testing"""

    async def parse(self) -> AsyncGenerator[List[BaseIndex], None]:
        yield TEST_VECTORS


class MockDatabase(BaseVectorDatabase):
    """Mock vector database class for testing"""

    async def setup(self) -> None:
        pass

    async def add_vectors(self, vectors: List[Vector]) -> None:
        pass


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
    indexer = VectorIndexer(mock_parser, mock_database, 10)

    # Assert
    assert indexer.parser == mock_parser
    assert indexer.database == mock_database
    assert indexer.max_active_tasks == 10


@patch.object(MockDatabase, "setup")
@patch.object(MockDatabase, "add_vectors")
@pytest.mark.asyncio
async def test_vector_indexer_index_empty_data(
    mock_add_vectors: MagicMock,
    mock_setup: MagicMock,
    mock_parser: BaseFileParser,
    mock_database: BaseVectorDatabase,
):
    """Test that the index method handles empty data correctly."""

    async def data_generator():
        yield TEST_VECTORS

    # Arrange
    mock_parser.parse = data_generator
    indexer = VectorIndexer(mock_parser, mock_database)

    # Act
    await indexer.index()

    # Assert
    assert mock_setup.called
    assert mock_add_vectors.called


@patch.object(MockDatabase, "setup")
@patch.object(MockDatabase, "add_vectors")
@pytest.mark.asyncio
async def test_vector_indexer_index(
    mock_add_vectors: MagicMock,
    mock_setup: MagicMock,
    mock_parser: BaseFileParser,
    mock_database: BaseVectorDatabase,
):
    """Test that the index method of the vector indexer works correctly"""

    async def data_generator():
        yield TEST_VECTORS

    # Mock the async generator
    mock_parser.parse = data_generator

    # Arrange
    indexer = VectorIndexer(mock_parser, mock_database)

    # Act
    await indexer.index()

    # Assert
    assert mock_setup.called
    assert mock_add_vectors.called
    assert mock_add_vectors.call_args_list[0][0][0] == TEST_VECTORS


@pytest.mark.asyncio
async def test_vector_indexer_database_setup_exception(
    mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that an exception from the database is handled correctly."""

    # Mock the database's setup to raise an exception
    mock_database.setup = MagicMock(side_effect=Exception("Database error"))

    indexer = VectorIndexer(mock_parser, mock_database)

    # Act & Assert
    with patch("src.tekstack_assistant.util.logger.AppLogger.info"), patch(
        "src.tekstack_assistant.util.logger.AppLogger.error"
    ), patch("src.tekstack_assistant.util.logger.AppLogger.exception"):
        with pytest.raises(IndexingError) as exc_info:
            await indexer.index()

    assert "Database error" in str(exc_info.value.description)


@patch.object(MockDatabase, "setup")
@pytest.mark.asyncio
async def test_vector_indexer_database_exception(
    mock_setup: MagicMock,
    caplog: LogCaptureFixture,
    mock_parser: BaseFileParser,
    mock_database: BaseVectorDatabase,
):
    """Test that an exception from the database is handled correctly."""

    # Arrange
    async def data_generator():
        yield TEST_VECTORS

    # Mock the async generator
    mock_parser.parse = data_generator

    with caplog.at_level(logging.ERROR):  # Assuming your log level for exceptions is ERROR
        with patch.object(mock_database, "add_vectors", side_effect=Exception("Database error")):
            indexer = VectorIndexer(mock_parser, mock_database)

            # Act
            await indexer.index()

            # Give some time for asynchronous logging to occur
            await asyncio.sleep(1)

            # Assert
            assert "Database error" in caplog.text


@pytest.mark.asyncio
async def test_vector_indexer_index_exception(
    mock_parser: BaseFileParser, mock_database: BaseVectorDatabase
):
    """Test that an exception is raised when indexing fails"""

    # Arrange
    mock_parser.parse = MagicMock(side_effect=Exception("Parse exception"))
    indexer = VectorIndexer(mock_parser, mock_database)

    # Act & Assert
    with pytest.raises(IndexingError) as exc_info:
        await indexer.index()

    assert "Parse exception" in str(exc_info.value.description)
