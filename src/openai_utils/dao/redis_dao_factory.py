"""
This module provides a factory for creating RedisDAO instances.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Optional, Union

from flask import Flask
from redis import ConnectionPool
from werkzeug.local import LocalProxy

from ..util.flask_utils import get_config_value
from .redis_dao import RedisDAO
from .redis_dao_json import JSONRedisDAO
from .redis_dao_search import SearchRedisDAO


class RedisDAOFactory:
    """Factory class for managing RedisDAO, JSONRedisDAO, and SearchRedisDAO creation."""

    _connection_pool: Optional[ConnectionPool] = None

    @classmethod
    def get_connection_pool(
        cls, host: str, port: int, db: int, password: str, max_connections: int
    ) -> ConnectionPool:
        """Create and return a Redis connection pool if it doesn't exist,
        otherwise return the existing one.

        Args:
            host (str): Redis host address.
            port (int): Redis port.
            db (int): Redis database number.
            password (str): Redis password.
            max_connections (int): Max connections for Redis.

        Returns:
            Redis connection pool object.
        """
        if cls._connection_pool is None:
            cls._connection_pool = ConnectionPool(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=True,
                max_connections=max_connections,
            )
        return cls._connection_pool

    @staticmethod
    def create_redis_dao(app: LocalProxy[Flask]) -> RedisDAO:
        """
        Create and return a RedisDAO object using the Flask app's configuration.

        Args:
            app (LocalProxy[Flask]): The Flask application or a proxy to it.
                This application's configuration is used to establish the connection
                to the Redis instance.

        Returns:
            RedisDAO: RedisDAO object.
        """
        max_connections = get_config_value(app.config, "REDIS_MAX_CONNECTIONS", int)
        host = get_config_value(app.config, "REDIS_HOST", str)
        port = get_config_value(app.config, "REDIS_PORT", int)
        db = get_config_value(app.config, "REDIS_DB", int)
        password = get_config_value(app.config, "REDIS_PASSWORD", str)

        connection_pool = RedisDAOFactory.get_connection_pool(
            host, port, db, password, max_connections
        )
        return RedisDAO(connection_pool=connection_pool)

    @staticmethod
    def create_json_dao(app: LocalProxy[Flask]) -> JSONRedisDAO:
        """
        Create and return a JSONRedisDAO object using the Flask app's configuration.

        Args:
            app (LocalProxy[Flask]): The Flask application or a proxy to it.
                This application's configuration is used to establish the connection
                to the Redis instance.

        Returns:
            JSONRedisDAO: JSONRedisDAO object.
        """
        max_connections = get_config_value(app.config, "REDIS_MAX_CONNECTIONS", int)
        host = get_config_value(app.config, "REDIS_HOST", str)
        port = get_config_value(app.config, "REDIS_PORT", int)
        db = get_config_value(app.config, "REDIS_DB", int)
        password = get_config_value(app.config, "REDIS_PASSWORD", str)

        connection_pool = RedisDAOFactory.get_connection_pool(
            host, port, db, password, max_connections
        )
        return JSONRedisDAO(connection_pool=connection_pool)

    @staticmethod
    def create_search_dao(
        app: LocalProxy[Flask], search_index_name: Optional[str] = None
    ) -> SearchRedisDAO:
        """
        Create and return a SearchRedisDAO object using the Flask app's configuration.

        Args:
            app (LocalProxy[Flask]): The Flask application or a proxy to it.
                This application's configuration is used to establish the connection
                to the Redis instance.
            search_index_name (Optional[str]): The name of the index used by the Search client.
                If not provided, the Search client will not be initialized.

        Returns:
            SearchRedisDAO: SearchRedisDAO object.
        """
        max_connections = get_config_value(app.config, "REDIS_MAX_CONNECTIONS", int)
        host = get_config_value(app.config, "REDIS_HOST", str)
        port = get_config_value(app.config, "REDIS_PORT", int)
        db = get_config_value(app.config, "REDIS_DB", int)
        password = get_config_value(app.config, "REDIS_PASSWORD", str)

        connection_pool = RedisDAOFactory.get_connection_pool(
            host, port, db, password, max_connections
        )
        return SearchRedisDAO(connection_pool=connection_pool, search_index_name=search_index_name)

    @classmethod
    def create_with_existing_pool(
        cls, dao_type: str, search_index_name: Optional[str] = None
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Create and return a new DAO object using the existing connection pool.

        Args:
            dao_type (str): The type of DAO to create. Valid values are 'redis', 'json', and 'search'.
            search_index_name (Optional[str], optional): The name of the index used by the Search
                client. If not provided, the Search client will not be initialized.

        Raises:
            ValueError: If no connection pool has been created yet or if an invalid dao_type is provided.

        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.
        """
        if cls._connection_pool is None:
            raise ValueError(
                "No existing connection pool found. Initialize the connection pool first."
            )

        if dao_type == "redis":
            return RedisDAO(connection_pool=cls._connection_pool)
        elif dao_type == "json":
            return JSONRedisDAO(connection_pool=cls._connection_pool)
        elif dao_type == "search":
            return SearchRedisDAO(
                connection_pool=cls._connection_pool, search_index_name=search_index_name
            )
        else:
            raise ValueError(
                f"Invalid dao_type '{dao_type}'. Valid values are 'redis', 'json', and 'search'."
            )

    @classmethod
    def create_with_new_pool(
        cls,
        dao_type: str,
        host: str,
        port: int,
        db: int,
        password: str,
        max_connections: int,
        search_index_name: Optional[str] = None,
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Create and return a new DAO object using a new connection pool.

        Args:
            dao_type (str): The type of DAO to create. Valid values are 'redis', 'json', and 'search'.
            host (str): Redis host address.
            port (int): Redis port.
            db (int): Redis database number.
            password (str): Redis password.
            max_connections (int): Max connections for Redis.
            search_index_name (Optional[str], optional): The name of the index used by the Search
                client. If not provided, the Search client will not be initialized.

        Raises:
            ValueError: If an invalid dao_type is provided.

        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.
        """
        connection_pool = cls.get_connection_pool(host, port, db, password, max_connections)

        if dao_type == "redis":
            return RedisDAO(connection_pool=connection_pool)
        elif dao_type == "json":
            return JSONRedisDAO(connection_pool=connection_pool)
        elif dao_type == "search":
            return SearchRedisDAO(
                connection_pool=connection_pool, search_index_name=search_index_name
            )
        else:
            raise ValueError(
                f"Invalid dao_type '{dao_type}'. Valid values are 'redis', 'json', and 'search'."
            )
