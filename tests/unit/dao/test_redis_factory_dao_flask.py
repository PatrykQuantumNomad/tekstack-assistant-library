"""
Unit test for the redis factory dao flask extension.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import patch

import pytest
from flask import Flask
from redis import ConnectionPool

from src.tekstack_assistant.dao.redis_dao import RedisDAO
from src.tekstack_assistant.dao.redis_dao_factory_flask import FlaskRedisDAOFactory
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
        pool = FlaskRedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
        assert isinstance(pool, ConnectionPool)


def test_connection_pool_creation():
    """Test the connection pool creation."""
    pool1 = FlaskRedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
    pool2 = FlaskRedisDAOFactory.get_connection_pool("localhost", 6379, 0, "password", 10)
    assert pool1 is pool2


def test_create():
    """Test the create method."""
    config = {
        "REDIS_MAX_CONNECTIONS": 10,
        "REDIS_HOST": "localhost",
        "REDIS_PORT": 6379,
        "REDIS_DB": 0,
        "REDIS_PASSWORD": "password",
    }
    app = Flask("test")
    app.config = config

    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory.get_connection_pool",
        return_value=MockConnectionPool(),
    ) as mocked_get_pool:
        dao = FlaskRedisDAOFactory.create_redis_dao_for_flask(app)
        mocked_get_pool.assert_called_with("localhost", 6379, 0, "password", 10)
        assert isinstance(dao, RedisDAO)


def test_multiple_dao_creations():
    """Test multiple dao creations."""
    dao1 = FlaskRedisDAOFactory.create_redis_dao(
        dao_type="redis", host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    dao2 = FlaskRedisDAOFactory.create_redis_dao(
        dao_type="json", host="localhost", port=6379, db=0, password="password", max_connections=10
    )
    assert isinstance(dao1, RedisDAO)
    assert isinstance(dao2, JSONRedisDAO)


def test_missing_config():
    """Test missing config."""
    app = Flask("test")
    with pytest.raises(KeyError):
        FlaskRedisDAOFactory.create_redis_dao_for_flask(app)


def test_invalid_config_value():
    """Test invalid config value."""
    config = {
        "REDIS_MAX_CONNECTIONS": 10,
        "REDIS_HOST": "localhost",
        "REDIS_PORT": "invalid_port",
        "REDIS_DB": 0,
        "REDIS_PASSWORD": "password",
    }
    app = Flask("test")
    app.config = config

    with pytest.raises(TypeError):
        FlaskRedisDAOFactory.create_redis_dao_for_flask(app)


def test_create_with_search_index_name():
    """Test the create method with a search index name."""
    config = {
        "REDIS_MAX_CONNECTIONS": 10,
        "REDIS_HOST": "localhost",
        "REDIS_PORT": 6379,
        "REDIS_DB": 0,
        "REDIS_PASSWORD": "password",
    }
    app = Flask("test")
    app.config = config
    search_index_name = "test_index"

    with patch(
        "src.tekstack_assistant.dao.redis_dao_factory.RedisDAOFactory.get_connection_pool",
        return_value=MockConnectionPool(),
    ) as mocked_get_pool:
        dao = FlaskRedisDAOFactory.create_redis_dao_for_flask(
            app, dao_type="search", search_index_name=search_index_name
        )
        mocked_get_pool.assert_called_with("localhost", 6379, 0, "password", 10)
        assert isinstance(dao, SearchRedisDAO)
        assert dao.search_index_name == search_index_name
