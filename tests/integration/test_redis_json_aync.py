"""
Integration Tests for AsyncJSONRedisDAO using a local Redis container.

This module contains integration tests for the AsyncJSONRedisDAO class. 
It uses the testcontainers library to spin up a local Redis instance
inside a Docker container.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio
from typing import Any, AsyncGenerator, Callable, Coroutine, List

import pytest
import pytest_asyncio
from pytest import FixtureRequest
from testcontainers.redis import RedisContainer

from src.tekstack_assistant.dao.redis_dao_factory_async import AsyncRedisDAOFactory
from src.tekstack_assistant.dao.redis_dao_json_async import AsyncJSONRedisDAO

# The type for a function that, when awaited, produces an AsyncJSONRedisDAO
DAOFactory = Callable[[], Coroutine[None, None, AsyncJSONRedisDAO]]


@pytest_asyncio.fixture(scope="function")
async def create_redis(
    request: FixtureRequest, redis_container: RedisContainer
) -> AsyncGenerator[DAOFactory, None]:
    """Fixture to provide AsyncSearchRedisDAO object."""

    teardown_clients: List[Callable[[], Coroutine[Any, Any, None]]] = []

    async def dao_factory() -> AsyncJSONRedisDAO:
        # Generate a unique index name based on the test function's name
        search_index_name = f"index_async_{request.node.name}"

        # Connection configuration
        host: str = redis_container.get_container_host_ip()
        port: int = int(redis_container.get_exposed_port(6379))
        db: int = 0
        password: str = None  # Assuming no password for the test container
        max_connections: int = 10  # Arbitrary number, adjust as needed

        # Create the DAO
        dao = AsyncRedisDAOFactory.create_redis_dao(
            dao_type="json",
            host=host,
            port=port,
            db=db,
            password=password,
            max_connections=max_connections,
        )

        # Assert that the returned DAO is indeed a AsyncJSONRedisDAO
        assert isinstance(dao, AsyncJSONRedisDAO), "Expected a AsyncJSONRedisDAO instance"

        async def teardown() -> None:
            await dao.client.aclose(close_connection_pool=True)

        teardown_clients.append(teardown)
        return dao

    yield dao_factory

    for teardown in teardown_clients:
        await teardown()


@pytest_asyncio.fixture(scope="function")
async def json_redis_dao(create_redis: DAOFactory) -> AsyncJSONRedisDAO:
    """Fixture to provide AsyncJSONRedisDAO object."""
    return await create_redis()


@pytest.mark.asyncio
async def test_json_redis_set_get(json_redis_dao: AsyncJSONRedisDAO):
    """Test AsyncJSONRedisDAO set_json and get_json functionality"""

    key, value = "test_key", {"data": "test_value"}
    await json_redis_dao.set_json(key, value)
    retrieved_value = await json_redis_dao.get_json(key)
    assert retrieved_value == value


@pytest.mark.asyncio
async def test_json_redis_delete(json_redis_dao: AsyncJSONRedisDAO):
    """Test AsyncJSONRedisDAO delete_json functionality"""

    key, value = "test_key", {"data": "test_value"}
    await json_redis_dao.set_json(key, value)
    await json_redis_dao.delete_json(key)
    retrieved_value = await json_redis_dao.get_json(key)
    assert retrieved_value is None


@pytest.mark.asyncio
async def test_json_redis_merge(json_redis_dao: AsyncJSONRedisDAO):
    """Test AsyncJSONRedisDAO merge_json functionality"""

    key = "test_merge_key"
    initial_value = {"data": "initial_value", "unchanged": "original"}
    merge_value = {"data": "merged_value", "new_field": "new_value"}

    # Set the initial value
    await json_redis_dao.set_json(key, initial_value)

    # Merge the new value
    await json_redis_dao.merge_json(key, merge_value)

    # Retrieve the merged value
    retrieved_value = await json_redis_dao.get_json(key)

    # Check if the values have been merged correctly
    expected_value = {
        "data": "merged_value",  # This should be updated
        "unchanged": "original",  # This should remain the same
        "new_field": "new_value",  # This is the new field added
    }
    assert retrieved_value == expected_value


@pytest.mark.asyncio
async def test_json_redis_concurrent_access(json_redis_dao: AsyncJSONRedisDAO):
    """Test concurrent access to AsyncJSONRedisDAO"""

    key = "test_concurrent_key"

    # Semaphore to limit the number of simultaneous connections
    semaphore = asyncio.Semaphore(1)

    async def increment_value():
        async with semaphore:
            current_value = await json_redis_dao.get_json(key)
            if current_value is None:
                current_value = {"counter": 0}
            current_value["counter"] += 1
            await json_redis_dao.set_json(key, current_value)

    # Spawn multiple concurrent tasks to increment the counter
    tasks = [increment_value() for _ in range(100)]
    await asyncio.gather(*tasks)

    # Check if the counter has been incremented correctly
    retrieved_value = await json_redis_dao.get_json(key)
    assert retrieved_value["counter"] == 100
