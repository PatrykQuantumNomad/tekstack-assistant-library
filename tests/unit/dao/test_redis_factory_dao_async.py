"""
Unit test for the async redis factory dao.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import patch

import pytest
from redis.asyncio import ConnectionPool

from src.tekstack_assistant.dao.redis_dao_factory_async import AsyncRedisDAOFactory
from src.tekstack_assistant.dao.redis_dao_search_async import AsyncSearchRedisDAO


def test_get_connection_pool():
    """Test the get_connection_pool method."""
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory_async.AsyncRedisDAOFactory._connection_pool",
        None,
    ):
        pool = AsyncRedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
        assert isinstance(pool, ConnectionPool)


def test_connection_pool_creation():
    """Test the connection pool creation."""
    pool1 = AsyncRedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
    pool2 = AsyncRedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
    assert pool1 is pool2


def test_multiple_dao_creations():
    """Test multiple dao creations."""
    dao1 = AsyncRedisDAOFactory.create_redis_dao(
        dao_type="search",
        host="localhost",
        port=6379,
        db=0,
        password="password",
        max_connections=10,
        search_index_name="test",
    )
    assert isinstance(dao1, AsyncSearchRedisDAO)


def test_create_redis_dao_with_existing_pool_without_existing_pool():
    """Test the create_redis_dao_with_existing_pool method without an existing pool."""
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory_async.AsyncRedisDAOFactory._connection_pool",
        None,
    ):
        with pytest.raises(
            ValueError,
            match="No existing connection pool found. Initialize the connection pool first.",
        ):
            AsyncRedisDAOFactory.create_redis_dao_with_existing_pool(
                dao_type="search", search_index_name="test"
            )


def test_create_redis_dao_with_existing_pool_no_pool():
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory_async.AsyncRedisDAOFactory._connection_pool",
        None,
    ):
        with pytest.raises(ValueError):
            AsyncRedisDAOFactory.create_redis_dao_with_existing_pool(
                dao_type="search", search_index_name="test"
            )


def test_create_redis_dao_with_existing_pool_with_pool():
    AsyncRedisDAOFactory._connection_pool = ConnectionPool(
        host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    dao = AsyncRedisDAOFactory.create_redis_dao_with_existing_pool(
        dao_type="search", search_index_name="test"
    )
    assert isinstance(dao, AsyncSearchRedisDAO)


def test_dao_properties():
    """Test the dao properties."""
    dao = AsyncRedisDAOFactory.create_redis_dao(
        dao_type="search",
        host="localhost",
        port=6379,
        db=0,
        password="password",
        max_connections=10,
        search_index_name="test_index",
    )
    assert dao.client.connection_pool is not None
    assert dao.search_index_name == "test_index"


def test_create_redis_dao_search_without_index():
    """Test the create method with a search index name."""
    with pytest.raises(ValueError):
        dao = AsyncRedisDAOFactory.create_redis_dao(
            dao_type="search",
            host="localhost",
            port=6379,
            db=0,
            password="password",
            max_connections=10,
        )


def test_create_redis_dao_search_with_index():
    """Test the create method with a search index name and a search"""
    dao = AsyncRedisDAOFactory.create_redis_dao(
        dao_type="search",
        host="localhost",
        port=6379,
        db=0,
        password="password",
        max_connections=10,
        search_index_name="test_index",
    )
    assert isinstance(dao, AsyncSearchRedisDAO)
    assert dao.search_index_name == "test_index"


def test_create_redis_dao_invalid_type():
    """Test the create method with an invalid dao type."""
    with pytest.raises(ValueError):
        AsyncRedisDAOFactory.create_redis_dao(
            dao_type="invalid",
            host="localhost",
            port=6379,
            db=0,
            password="password",
            max_connections=10,
        )
