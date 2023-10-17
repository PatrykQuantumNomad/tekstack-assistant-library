"""
Unit test for the JSON redis dao.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import MagicMock, PropertyMock

import pytest
from redis import ConnectionPool
from redis.exceptions import ResponseError

from src.tekstack_assistant.dao.redis_dao_json import JSONRedisDAO


@pytest.fixture
def redis_json_dao() -> JSONRedisDAO:
    """Creates a JSON Redis DAO."""

    connection_pool = ConnectionPool()
    redis_dao = JSONRedisDAO(connection_pool)
    redis_dao.client = MagicMock()

    # Mock the json_client property to return a MagicMock
    type(redis_dao).json_client = PropertyMock(return_value=MagicMock())

    return redis_dao


def test_set_json(redis_json_dao: JSONRedisDAO):
    """Tests the set_json method of the JSONRedisDAO object."""

    # Act
    redis_json_dao.set_json("key", {"test": "value"})

    # Assert
    redis_json_dao.json_client.set.assert_called_once_with(
        name="key", path="$", obj={"test": "value"}
    )


def test_get_json(redis_json_dao: JSONRedisDAO):
    """Tests the get_json method of the JSONRedisDAO object."""

    # Act
    redis_json_dao.get_json("key")

    # Assert
    redis_json_dao.json_client.get.assert_called_once_with(name="key")


def test_delete_json(redis_json_dao: JSONRedisDAO):
    """Tests the delete_json method of the JSONRedisDAO object."""

    # Act
    redis_json_dao.delete_json("key")

    # Assert
    redis_json_dao.json_client.delete.assert_called_once_with("key")


def test_merge_json(redis_json_dao: JSONRedisDAO):
    """Tests the merge_json method of the JSONRedisDAO object."""

    # Act
    result = redis_json_dao.merge_json("key", {"test": "value"})

    # Assert
    assert result is True
    redis_json_dao.json_client.merge.assert_called_once_with("key", "$", {"test": "value"})


def test_merge_json_error(redis_json_dao: JSONRedisDAO):
    """Tests the merge_json method of the JSONRedisDAO object with error."""

    # Arrange
    redis_json_dao.json_client.merge = MagicMock(side_effect=ResponseError)

    # Act
    result = redis_json_dao.merge_json("key", {"test": "value"})

    # Assert
    assert result is False
    redis_json_dao.json_client.merge.assert_called_once_with("key", "$", {"test": "value"})
