from ....dao.redis_dao_search_async import AsyncSearchRedisDAO as AsyncSearchRedisDAO
from ....model.index import Vector as Vector
from ....util.logger import AppLogger as AppLogger
from .indexer import BaseVectorDatabase as BaseVectorDatabase
from _typeshed import Incomplete
from redis.commands.search.field import Field as Field
from typing import List

class RedisAdapter(BaseVectorDatabase):
    VECTOR_FIELD_NAME: str
    PREFIX: str
    redis_dao: Incomplete
    vector_dim: Incomplete
    distance_metric: Incomplete
    def __init__(self, redis_dao: AsyncSearchRedisDAO, vector_dim: int = ..., distance_metric: str = ...) -> None: ...
    async def setup(self) -> None: ...
    async def add_vectors(self, vectors: List[Vector]) -> None: ...
