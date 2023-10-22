"""
This module provides a Data Access Object (DAO) for managing interactions
with async Redis using the RedisJSON module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from datetime import timedelta
from typing import Any, Dict, List, Union

from redis.asyncio import ConnectionPool as AsyncConnectionPool
from redis.asyncio import Redis as AsyncRedis
from redis.commands.json import JSON
from redis.exceptions import ResponseError

from ..util.logger import AppLogger

JsonType = Union[str, int, float, bool, None, Dict[str, Any], List[Any]]


class AsyncJSONRedisDAO:
    """DAO class for managing Redis JSON interactions.

    This class provides methods to interact with a Redis database using the RedisJSON module,
    including setting, getting, merging, and deleting JSON objects.

    Attributes:
        client (Redis): The Redis client instance.
        _json_client (Optional[JSON]): The Redis JSON client instance.
    """

    def __init__(self, connection_pool: AsyncConnectionPool):
        """
        Initialize the Redis JSON DAO with a connection pool.

        Args:
            connection_pool (AsyncConnectionPool): The connection pool to use with the Redis client.
        """
        self.client = AsyncRedis(connection_pool=connection_pool)
        self._json_client = self.client.json()

    @property
    def json_client(self) -> JSON:
        """
        Get or create the JSON client from the Redis client.

        Returns:
            JSON: The JSON client from the Redis client.
        """
        return self._json_client

    async def close(self):
        """Close the connection or release it back to the pool."""
        await self.client.aclose()

    async def set_json(self, key: str, value: dict[str, Any]) -> bool:
        """
        Store a Python dictionary in Redis as a JSON object.

        Args:
            key (str): The key used to store the JSON object in Redis.
            value (Dict[str, Any]): The JSON object to store in Redis.

        Returns:
            bool: True if the operation was successful, otherwise False.
        """
        return await self.json_client.set(name=key, path="$", obj=value)

    async def get_json(self, key: str) -> List[JsonType]:
        """
        Retrieve a JSON object from Redis and return it as a Python dictionary.

        Args:
            key (str): The key used to retrieve the JSON object from Redis.

        Returns:
            List[JsonType]: The JSON object retrieved from Redis as a dictionary.
        """
        result: List[JsonType] = await self.json_client.get(name=key)
        return result

    async def delete_json(self, key: str) -> int:
        """
        Delete a JSON object from Redis.

        Args:
            key (str): The key used to delete the JSON object from Redis.

        Returns:
            int: The number of keys that were removed.
        """
        return await self.json_client.delete(key)

    async def merge_json(self, key: str, value: dict[str, Any]) -> bool:
        """
        Merge a Python dictionary into an existing JSON object in Redis.

        Args:
            key (str): The key used to retrieve the JSON object from Redis.
            value (Dict[str, Any]): The Python dictionary to merge into the JSON object.

        Returns:
            bool: True if the operation was successful, otherwise False.
        """
        try:
            await self.json_client.merge(key, "$", value)
            return True
        except ResponseError as exc:
            AppLogger.exception("Failed to merge JSON. Error: %s", str(exc))
            return False

    async def set_and_expire_json(
        self, key: str, value: dict[str, Any], expire_time: timedelta
    ) -> bool:
        """
        Store a Python dictionary in Redis as a JSON object and set an expiration time.

        Args:
            key (str): The key used to store the JSON object in Redis.
            value (Any): The JSON object to store in Redis.
            expire_time (timedelta): The expiration time for the JSON object.

        Returns
            True if the operation was successful, False otherwise.

        This method uses the RedisJSON module to store a dictionary as a JSON object in Redis.
        The RedisJSON module provides a set of commands that allow manipulating JSON values
        just like any other Redis data type.
        """
        return_value: bool = False

        return_value = await self.set_json(key, value)

        if return_value:
            await self.client.expire(key, expire_time)

        return return_value
