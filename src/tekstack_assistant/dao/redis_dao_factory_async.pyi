from ..util.logger import AppLogger as AppLogger
from .redis_dao_json_async import AsyncJSONRedisDAO as AsyncJSONRedisDAO
from .redis_dao_search_async import AsyncSearchRedisDAO as AsyncSearchRedisDAO
from redis.asyncio import ConnectionPool
from typing import Optional, Union

class AsyncRedisDAOFactory:
    @classmethod
    def get_connection_pool(cls, host: str, port: int, db: int, password: str, max_connections: int, decode_responses: bool = ...) -> ConnectionPool: ...
    @classmethod
    async def reset_connection_pool(cls) -> None: ...
    @classmethod
    def choose_dao(cls, dao_type: str, connection_pool: ConnectionPool, search_index_name: Optional[str] = ...) -> Union[AsyncSearchRedisDAO, AsyncJSONRedisDAO]: ...
    @classmethod
    def create_redis_dao_with_existing_pool(cls, dao_type: str, search_index_name: Optional[str] = ...) -> Union[AsyncSearchRedisDAO, AsyncJSONRedisDAO]: ...
    @classmethod
    def create_redis_dao(cls, dao_type: str, host: str, port: int, db: int, password: str, max_connections: int, search_index_name: Optional[str] = ..., decode_responses: bool = ...) -> Union[AsyncSearchRedisDAO, AsyncJSONRedisDAO]: ...
