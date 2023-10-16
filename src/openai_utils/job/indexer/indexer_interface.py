"""
This module defines the abstract base classes for indexers within the system.
The `BaseIndexer` class serves as the foundation for specific indexer implementations,
ensuring a consistent interface and behavior across different indexing strategies.

The module also provides methods for registering necessary connectors,
which are essential components in the indexing process. These connectors typically
involve parsing data from a source and indexing it into a target database.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from abc import ABC, abstractmethod

from .registry import indexer_component_registry
from .vector.jsonl_parser import JSONLVectorParser


class BaseIndexer(ABC):
    """
    Abstract base class for indexers.

    Provides the foundational structure and methods for registering and indexing components.
    Indexers are responsible for coordinating the indexing process, typically involving
    parsing data from a source and indexing it into a target database.
    """

    def __init__(self):
        """Initialize indexer by registering necessary connectors."""
        self._register_connectors()

    def _register_connectors(self):
        """
        Register necessary connectors.
        """
        indexer_component_registry.register_file_parser(
            "nexa_parser_file_jsonl_vector", JSONLVectorParser
        )

    @abstractmethod
    async def index(self) -> None:
        """
        Index data from the source to the target database.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError("Subclasses must implement this method.")
