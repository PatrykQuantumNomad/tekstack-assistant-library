"""
Integration Tests for RedisDAO using a local Redis container.

This module contains integration tests for the RedisDAO class. It uses the testcontainers
library to spin up a local Redis instance inside a Docker container. The tests ensure that
the RedisDAO methods interact correctly with the Redis instance.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import Generator

import pytest
from testcontainers.redis import RedisContainer

from src.openai_utils.dao.redis_dao import RedisDAO
from src.openai_utils.dao.redis_dao_factory import RedisDAOFactory


@pytest.fixture(scope="module")
def redis_container() -> Generator[RedisContainer, None, None]:
    """Fixture to setup and teardown Redis container"""
    with RedisContainer(image="redis/redis-stack:latest") as get_redis_container:
        yield get_redis_container


@pytest.fixture(scope="module")
def redis_dao(redis_container: RedisContainer) -> RedisDAO:
    """Fixture to provide RedisDAO object"""

    host = redis_container.get_container_host_ip()
    port: int = int(redis_container.get_exposed_port(6379))
    db = 0
    password = None  # Assuming no password for the test container
    max_connections = 10  # Arbitrary number, adjust as needed

    # Using the RedisDAOFactory to create the connection pool
    dao = RedisDAOFactory.create_with_new_pool(
        dao_type="redis",
        host=host,
        port=port,
        db=db,
        password=password,
        max_connections=max_connections,
    )

    # Assert that the returned DAO is indeed a RedisDAO
    assert isinstance(dao, RedisDAO), "Expected a RedisDAO instance"

    return dao


def test_redis_set_get(redis_dao: RedisDAO):
    """Test RedisDAO set and get functionality"""

    key, value = "test_key", "test_value"
    redis_dao.set(key, value)
    retrieved_value = redis_dao.get(key)
    assert retrieved_value == value


def test_redis_delete(redis_dao: RedisDAO):
    """Test RedisDAO delete functionality"""

    key, value = "test_key", "test_value"
    redis_dao.set(key, value)
    redis_dao.delete(key)
    retrieved_value = redis_dao.get(key)
    assert retrieved_value is None


def test_redis_exists(redis_dao: RedisDAO):
    """Test RedisDAO exists functionality."""

    key, value = "test_key", "test_value"
    redis_dao.set(key, value)
    assert redis_dao.exists(key)
    redis_dao.delete(key)
    assert not redis_dao.exists(key)
