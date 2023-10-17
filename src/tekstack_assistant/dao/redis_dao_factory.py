"""
This module provides a factory class for managing the creation
of different types of Redis Data Access Objects (DAOs).
These DAOs include RedisDAO, JSONRedisDAO, and SearchRedisDAO.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Optional, Union

from redis import ConnectionPool, RedisError

from ..util.logger import AppLogger
from .redis_dao import RedisDAO
from .redis_dao_json import JSONRedisDAO
from .redis_dao_search import SearchRedisDAO


class RedisDAOFactory:
    """Factory class for managing RedisDAO, JSONRedisDAO, and SearchRedisDAO creation."""

    _connection_pool: Optional[ConnectionPool] = None

    @classmethod
    def get_connection_pool(
        cls,
        host: str,
        port: int,
        db: int,
        password: str,
        max_connections: int,
        decode_responses: bool = True,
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
            ConnectionPool: Redis connection pool object.
        """
        if cls._connection_pool is None:
            try:
                cls._connection_pool = ConnectionPool(
                    host=host,
                    port=port,
                    db=db,
                    password=password,
                    decode_responses=decode_responses,
                    max_connections=max_connections,
                    protocol=3,  # Using protocol 3 with version 5 or Redis lib.
                )
            except RedisError as exc:
                # Assuming AppLogger is imported and set up correctly
                AppLogger.error(f"Failed to create a Redis connection pool: {exc}")
                raise exc
        return cls._connection_pool

    @classmethod
    def reset_connection_pool(cls) -> None:
        """Reset the connection pool and log the reset action."""
        cls._connection_pool = None
        AppLogger.info("Connection pool reset.")

    @classmethod
    def _choose_dao(
        cls,
        dao_type: str,
        connection_pool: ConnectionPool,
        search_index_name: Optional[str] = None,
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Choose and return the appropriate DAO based on the dao_type.

        Args:
            dao_type (str): The type of DAO to create. Valid values are 'redis', 'json', and 'search'.
            connection_pool (ConnectionPool): The connection pool to use for the DAO.
            search_index_name (Optional[str]): The name of the index used by the Search client.

        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.

        Raises:
            ValueError: If an invalid dao_type is provided.
        """
        if dao_type == "redis":
            return RedisDAO(connection_pool=connection_pool)
        elif dao_type == "json":
            return JSONRedisDAO(connection_pool=connection_pool)
        elif dao_type == "search":
            if search_index_name is None:
                raise ValueError("Search index name not provided.")
            return SearchRedisDAO(
                connection_pool=connection_pool,
                search_index_name=search_index_name,
            )

        raise ValueError(
            f"Invalid dao_type '{dao_type}'. Valid values are 'redis', 'json', and 'search'."
        )

    @classmethod
    def create_redis_dao_with_existing_pool(
        cls, dao_type: str, search_index_name: Optional[str] = None
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Create and return a new DAO object using the existing connection pool.

        Args:
            dao_type (str): The type of DAO to create.
                Valid values are 'redis', 'json', and 'search'.
            search_index_name (Optional[str], optional): The name of the index used by the Search
                client. If not provided, the Search client will not be initialized.

        Raises:
            ValueError: If no connection pool has been created yet or
                if an invalid dao_type is provided.

        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.
        """
        if cls._connection_pool is None:
            raise ValueError(
                "No existing connection pool found. Initialize the connection pool first."
            )

        return cls._choose_dao(dao_type, cls._connection_pool, search_index_name)

    @classmethod
    def create_redis_dao(
        cls,
        dao_type: str,
        host: str,
        port: int,
        db: int,
        password: str,
        max_connections: int,
        search_index_name: Optional[str] = None,
        decode_responses: bool = True,
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Create and return a new DAO object using a new connection pool or existing one.

        Args:
            dao_type (str): The type of DAO to create.
                Valid values are 'redis', 'json', and 'search'.
            host (str): Redis host address.
            port (int): Redis port.
            db (int): Redis database number.
            password (str): Redis password.
            max_connections (int): Max connections for Redis.
            search_index_name (Optional[str], optional): The name of the index used by the Search
                client. If not provided, the Search client will not be initialized.
            decode_responses (bool, optional): Whether to decode responses from Redis.

        Raises:
            ValueError: If an invalid dao_type is provided.

        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.
        """
        connection_pool = cls.get_connection_pool(
            host, port, db, password, max_connections, decode_responses
        )

        return cls._choose_dao(dao_type, connection_pool, search_index_name)
