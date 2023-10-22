from ..util.logger import AppLogger as AppLogger
from .redis_dao import RedisDAO as RedisDAO
from .redis_dao_json import JSONRedisDAO as JSONRedisDAO
from .redis_dao_search import SearchRedisDAO as SearchRedisDAO
from redis import ConnectionPool
from typing import Optional, Union

class RedisDAOFactory:
    @classmethod
    def get_connection_pool(cls, host: str, port: int, db: int, password: str, max_connections: int, decode_responses: bool = ...) -> ConnectionPool: ...
    @classmethod
    def reset_connection_pool(cls) -> None: ...
    @classmethod
    def choose_dao(cls, dao_type: str, connection_pool: ConnectionPool, search_index_name: Optional[str] = ...) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: ...
    @classmethod
    def create_redis_dao_with_existing_pool(cls, dao_type: str, search_index_name: Optional[str] = ...) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: ...
    @classmethod
    def create_redis_dao(cls, dao_type: str, host: str, port: int, db: int, password: str, max_connections: int, search_index_name: Optional[str] = ..., decode_responses: bool = ...) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: ...
