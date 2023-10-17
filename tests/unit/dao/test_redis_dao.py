"""
Unit test for the redis dao.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import MagicMock

import pytest
from redis import ConnectionPool

from src.tekstack_assistant.dao.redis_dao import RedisDAO


@pytest.fixture
def redis_dao() -> RedisDAO:
    """Creates a RedisDAO object with a mock Redis object."""
    connection_pool = ConnectionPool()
    redis_dao = RedisDAO(connection_pool)
    redis_dao.client = MagicMock()
    return redis_dao


def test_set(redis_dao: RedisDAO):
    """Tests the set method of the RedisDAO object."""

    # Arrange
    redis_dao.client.set.return_value = True

    # Act
    result = redis_dao.set("key", "value")

    # Assert
    assert result is True
    redis_dao.client.set.assert_called_once_with("key", "value")


def test_set_failed(redis_dao: RedisDAO):
    """Tests the set method of the RedisDAO object when the Redis set fails."""

    # Arrange
    redis_dao.client.set = MagicMock(return_value=None)

    # Act
    result = redis_dao.set("key", "value")

    # Assert
    assert result is False
    redis_dao.client.set.assert_called_once_with("key", "value")


def test_get(redis_dao: RedisDAO):
    """Tests the get method of the RedisDAO object."""
    redis_dao.get("key")
    redis_dao.client.get.assert_called_once_with("key")


def test_exists(redis_dao: RedisDAO):
    """Tests the exists method of the RedisDAO object."""
    redis_dao.exists("key")
    redis_dao.client.exists.assert_called_once_with("key")


def test_delete(redis_dao: RedisDAO):
    """Tests the delete method of the RedisDAO object."""
    redis_dao.delete("key")
    redis_dao.client.delete.assert_called_once_with("key")


def test_close(redis_dao: RedisDAO):
    """Tests the close method of the RedisDAO object."""
    redis_dao.close()
    redis_dao.client.close.assert_called_once()


def test_get_keys(redis_dao: RedisDAO):
    """Tests the get_keys method of the RedisDAO object."""
    redis_dao.get_keys("pattern")
    redis_dao.client.keys.assert_called_once_with("pattern")
