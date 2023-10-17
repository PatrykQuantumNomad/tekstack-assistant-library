"""
This module provides a Data Access Object (DAO) for managing interactions with Redis.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Any, List

from redis import ConnectionPool, Redis


class RedisDAO:
    """DAO class for managing basic Redis interactions.

    This class provides methods to interact with a Redis database, including
    setting, getting, checking the existence of, and deleting keys.

    Attributes:
        client (Redis): The Redis client instance.
    """

    def __init__(self, connection_pool: ConnectionPool):
        """Initialize the Redis DAO with a connection pool

        Args:
            connection_pool (ConnectionPool): THe connection pool to use with Redis client.
        """
        self.client = Redis(connection_pool=connection_pool)

    def set(self, key: str, value: Any) -> bool:
        """
        Store a value in Redis associated with a specific key.

        Args:
            key (str): The unique identifier for the Redis entry.
            value (Any): The data to be stored in Redis.

        Returns:
            bool: True if the operation was successful, otherwise False.
        """
        result = self.client.set(key, value)
        if result is None:
            return False
        return result

    def get(self, key: str) -> Any:
        """
        Retrieve a value from Redis for a specific key.

        Args:
            key (str): The key for the Redis entry.

        Returns:
            Any: Value associated with 'key' if it exists, otherwise None.
        """
        return self.client.get(key)

    def exists(self, key: str) -> bool:
        """
        Check if a key exists in Redis.

        Args:
            key (str): The key for the Redis entry.

        Returns:
            bool: True if the key exists, otherwise False.
        """
        return self.client.exists(key) == 1

    def delete(self, key: str) -> bool:
        """
        Delete a key from Redis.

        Args:
            key (str): The key for the Redis entry.

        Returns:
            bool: True if the key was deleted, otherwise False.
        """
        return self.client.delete(key) == 1

    def close(self):
        """Close the connection with Redis server."""
        self.client.close()

    def get_keys(self, pattern: str) -> List[str]:
        """
        Retrieve all keys from Redis that match a given pattern.

        Args:
            pattern (str): The pattern to match.

        Returns:
            List[str]: A list of keys that match the pattern.
        """
        return self.client.keys(pattern)  # type: ignore
