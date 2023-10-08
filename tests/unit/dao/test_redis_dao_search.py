from unittest.mock import MagicMock

import pytest
from redis import ConnectionPool
from redis.commands.search.field import NumericField, TextField
from redis.exceptions import ResponseError

from src.openai_utils.dao.redis_dao_search import SearchRedisDAO

SEARCH_INDEX_NAME = "test_index"


@pytest.fixture
def redis_search_dao() -> SearchRedisDAO:
    """Create a SearchRedisDAO mock with a mock Redis and Search client."""

    # Mock the Redis client and the Redis Search module
    mock_redis = MagicMock()
    mock_search_client = MagicMock()

    # Set the mock Search client to be returned when 'ft' is called on mock_redis
    mock_redis.ft = MagicMock(return_value=mock_search_client)

    # Create a SearchRedisDAO instance
    connection_pool = ConnectionPool()
    search_dao = SearchRedisDAO(connection_pool, SEARCH_INDEX_NAME)

    # Set the mock Redis client and mock Search client in the SearchRedisDAO instance
    search_dao.client = mock_redis
    search_dao._search_client = mock_search_client

    return search_dao


def test_pipeline(redis_search_dao: SearchRedisDAO):
    """Tests the pipeline method of the SearchRedisDAO object."""
    # Act
    redis_search_dao.pipeline(transaction=True)

    # Assert
    redis_search_dao.client.pipeline.assert_called_once_with(transaction=True)


def test_search_index_info(redis_search_dao: SearchRedisDAO):
    """Tests the search_index_info method of the SearchRedisDAO object."""

    # Act
    redis_search_dao.search_index_info()

    # Assert
    redis_search_dao.client.ft().info.assert_called_once()
    redis_search_dao.search_client.info.assert_called_once()


def test_search_index_drop(redis_search_dao: SearchRedisDAO):
    """Tests the search_index_drop method of the SearchRedisDAO object."""

    # Act
    redis_search_dao.search_index_drop(delete_documents=False)

    # Assert
    redis_search_dao.client.ft().dropindex.assert_called_once_with(delete_documents=False)
    redis_search_dao.search_client.dropindex.assert_called_once_with(delete_documents=False)


def test_search_index_exists(redis_search_dao: SearchRedisDAO):
    """Tests the search_index_exists method of the SearchRedisDAO object."""

    # Act
    redis_search_dao.search_index_exists()

    # Assert
    redis_search_dao.client.ft().info.assert_called_once()
    redis_search_dao.search_client.info.assert_called_once()


def test_search_index_exists_response_error(redis_search_dao: SearchRedisDAO):
    """Tests the search_index_exists method when ResponseError is raised."""

    # Arrange
    redis_search_dao.search_client.info = MagicMock(side_effect=ResponseError)

    # Act
    result = redis_search_dao.search_index_exists()

    # Assert
    assert result is False
    redis_search_dao.search_client.info.assert_called_once()


def test_search_index_exists_no_error(redis_search_dao: SearchRedisDAO):
    """Tests the search_index_exists method when no error is raised."""

    # Arrange
    redis_search_dao.search_client.info = MagicMock()

    # Act
    result = redis_search_dao.search_index_exists()

    # Assert
    assert result is True
    redis_search_dao.search_client.info.assert_called_once()


def test_search_index_create(redis_search_dao: SearchRedisDAO):
    """Tests the search_index_create method of the SearchRedisDAO object."""

    # Arrange
    fields = [TextField("field1"), NumericField("field2")]

    # Act
    redis_search_dao.search_index_create(fields=fields, no_term_offsets=True, no_field_flags=True)

    # Assert
    redis_search_dao.search_client.create_index.assert_called_once_with(
        fields,
        no_term_offsets=True,
        no_field_flags=True,
        stopwords=None,
        max_text_fields=False,
        temporary=None,
        no_highlight=False,
        no_term_frequencies=False,
        skip_initial_scan=False,
    )
