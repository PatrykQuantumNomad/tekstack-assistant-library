"""
Unit test for the redis factory dao.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import patch

import pytest
from redis import ConnectionPool

from src.tekstack_assistant.dao.redis_dao import RedisDAO
from src.tekstack_assistant.dao.redis_dao_factory import RedisDAOFactory
from src.tekstack_assistant.dao.redis_dao_json import JSONRedisDAO
from src.tekstack_assistant.dao.redis_dao_search import SearchRedisDAO


# Mock for Redis ConnectionPool
class MockConnectionPool:
    def __init__(self):
        self.connection_kwargs = {"protocol": 3}


def test_get_connection_pool():
    """Test the get_connection_pool method."""
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory._connection_pool", None
    ):
        pool = RedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
        assert isinstance(pool, ConnectionPool)


def test_connection_pool_creation():
    """Test the connection pool creation."""
    pool1 = RedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
    pool2 = RedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
    assert pool1 is pool2


def test_multiple_dao_creations():
    """Test multiple dao creations."""
    dao1 = RedisDAOFactory.create_redis_dao(
        dao_type="redis", host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    dao2 = RedisDAOFactory.create_redis_dao(
        dao_type="json", host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    assert isinstance(dao1, RedisDAO)
    assert isinstance(dao2, JSONRedisDAO)


def test_create_redis_dao_with_existing_pool_without_existing_pool():
    """Test the create_redis_dao_with_existing_pool method without an existing pool."""
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory._connection_pool", None
    ):
        with pytest.raises(
            ValueError,
            match="No existing connection pool found. Initialize the connection pool first.",
        ):
            RedisDAOFactory.create_redis_dao_with_existing_pool(dao_type="redis")


def test_create_redis_dao_with_existing_pool_with_existing_pool():
    """Test the create_redis_dao_with_existing_pool method with an existing pool."""
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory._connection_pool",
        MockConnectionPool(),
    ):
        dao = RedisDAOFactory.create_redis_dao_with_existing_pool(dao_type="redis")
        assert isinstance(dao, RedisDAO)


def test_create_redis_dao_with_existing_pool_no_pool():
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory._connection_pool", None
    ):
        with pytest.raises(ValueError):
            RedisDAOFactory.create_redis_dao_with_existing_pool(dao_type="redis")


def test_create_redis_dao_with_existing_pool_with_pool():
    RedisDAOFactory._connection_pool = ConnectionPool(
        host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    dao = RedisDAOFactory.create_redis_dao_with_existing_pool(dao_type="redis")
    assert isinstance(dao, RedisDAO)


def test_dao_properties():
    """Test the dao properties."""
    dao = RedisDAOFactory.create_redis_dao(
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


def test_create_redis_dao_with_existing_pool_with_existing_pool_and_search_index():
    """Test the create_redis_dao_with_existing_pool method with an existing pool and a search index name."""
    search_index_name = "test_index"
    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory._connection_pool",
        MockConnectionPool(),
    ):
        dao = RedisDAOFactory.create_redis_dao_with_existing_pool(
            dao_type="search", search_index_name=search_index_name
        )
        assert isinstance(dao, SearchRedisDAO)
        assert dao.search_index_name == search_index_name


def test_create_redis_dao_redis():
    dao = RedisDAOFactory.create_redis_dao(
        dao_type="redis", host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    assert isinstance(dao, RedisDAO)


def test_create_redis_dao_json():
    dao = RedisDAOFactory.create_redis_dao(
        dao_type="json", host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    assert isinstance(dao, JSONRedisDAO)


def test_create_redis_dao_search_without_index():
    """Test the create method with a search index name."""
    with pytest.raises(ValueError):
        dao = RedisDAOFactory.create_redis_dao(
            dao_type="search",
            host="localhost",
            port=6379,
            db=0,
            password="password",
            max_connections=10,
        )


def test_create_redis_dao_search_with_index():
    dao = RedisDAOFactory.create_redis_dao(
        dao_type="search",
        host="localhost",
        port=6379,
        db=0,
        password="password",
        max_connections=10,
        search_index_name="test_index",
    )
    assert isinstance(dao, SearchRedisDAO)
    assert dao.search_index_name == "test_index"


def test_create_redis_dao_invalid_type():
    with pytest.raises(ValueError):
        RedisDAOFactory.create_redis_dao(
            dao_type="invalid",
            host="localhost",
            port=6379,
            db=0,
            password="password",
            max_connections=10,
        )
