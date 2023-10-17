"""
Integration Tests for JSONRedisDAO using a local Redis container.

This module contains integration tests for the JSONRedisDAO class. 
It uses the testcontainers library to spin up a local Redis instance
inside a Docker container.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import pytest
from testcontainers.redis import RedisContainer

from src.tekstack_assistant.dao.redis_dao_factory import RedisDAOFactory
from src.tekstack_assistant.dao.redis_dao_json import JSONRedisDAO


@pytest.fixture(scope="module")
def json_redis_dao(redis_container: RedisContainer) -> JSONRedisDAO:
    """Fixture to provide JSONRedisDAO object"""

    host = redis_container.get_container_host_ip()
    port: int = int(redis_container.get_exposed_port(6379))
    db = 0
    password = None  # Assuming no password for the test container
    max_connections = 10  # Arbitrary number, adjust as needed

    # Using the RedisDAOFactory to create the connection pool
    dao = RedisDAOFactory.create_redis_dao(
        dao_type="json",
        host=host,
        port=port,
        db=db,
        password=password,
        max_connections=max_connections,
    )

    # Assert that the returned DAO is indeed a JSONRedisDAO
    assert isinstance(dao, JSONRedisDAO), "Expected a JSONRedisDAO instance"

    return dao


def test_json_redis_set_get(json_redis_dao: JSONRedisDAO):
    """Test JSONRedisDAO set_json and get_json functionality"""

    key, value = "test_key", {"data": "test_value"}
    json_redis_dao.set_json(key, value)
    retrieved_value = json_redis_dao.get_json(key)
    assert retrieved_value == value


def test_json_redis_delete(json_redis_dao: JSONRedisDAO):
    """Test JSONRedisDAO delete_json functionality"""

    key, value = "test_key", {"data": "test_value"}
    json_redis_dao.set_json(key, value)
    json_redis_dao.delete_json(key)
    retrieved_value = json_redis_dao.get_json(key)
    assert retrieved_value is None


def test_json_redis_merge(json_redis_dao: JSONRedisDAO):
    """Test JSONRedisDAO merge_json functionality"""

    key = "test_merge_key"
    initial_value = {"data": "initial_value", "unchanged": "original"}
    merge_value = {"data": "merged_value", "new_field": "new_value"}

    # Set the initial value
    json_redis_dao.set_json(key, initial_value)

    # Merge the new value
    json_redis_dao.merge_json(key, merge_value)

    # Retrieve the merged value
    retrieved_value = json_redis_dao.get_json(key)

    # Check if the values have been merged correctly
    expected_value = {
        "data": "merged_value",  # This should be updated
        "unchanged": "original",  # This should remain the same
        "new_field": "new_value",  # This is the new field added
    }
    assert retrieved_value == expected_value
