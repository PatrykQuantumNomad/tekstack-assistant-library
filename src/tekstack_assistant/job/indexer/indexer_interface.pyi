import abc
from .registry import indexer_component_registry as indexer_component_registry
from .vector.jsonl_parser import JSONLVectorParser as JSONLVectorParser
from abc import ABC, abstractmethod

class BaseIndexer(ABC, metaclass=abc.ABCMeta):
    def __init__(self) -> None: ...
    @abstractmethod
    async def index(self) -> None: ...
