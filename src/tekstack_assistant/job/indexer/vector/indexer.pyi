import abc
from ....exception.custom_exceptions import IndexingError as IndexingError
from ....model.index import Vector as Vector
from ....util.logger import AppLogger as AppLogger
from ..indexer_interface import BaseIndexer as BaseIndexer
from ..parser_interface import BaseFileParser as BaseFileParser
from _typeshed import Incomplete
from abc import ABC, abstractmethod
from typing import List

class BaseVectorDatabase(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    async def setup(self) -> None: ...
    @abstractmethod
    async def add_vectors(self, vectors: List[Vector]) -> None: ...

class IndexingStatus:
    total_chunks_processed: int
    total_vectors_indexed: int
    errors_count: int
    last_error_message: str
    start_time: float
    def __init__(self) -> None: ...
    def log_status(self) -> None: ...

class VectorIndexer(BaseIndexer):
    parser: Incomplete
    database: Incomplete
    max_active_tasks: Incomplete
    status: Incomplete
    logging_interval: Incomplete
    force_log: bool
    def __init__(self, parser: BaseFileParser, database: BaseVectorDatabase, max_active_tasks: int = ..., logging_interval: int = ...) -> None: ...
    async def index(self) -> None: ...
