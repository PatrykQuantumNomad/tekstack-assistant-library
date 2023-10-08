"""
Indexer Component Registry

This module provides a centralized registry for managing components used by the Indexers.
It allows for dynamic registration and retrieval of file parsers and potentially other
components in the future.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import Any, Dict, Optional, Type

from ...util.logger import AppLogger
from .parser_interface import BaseFileParser


class IndexerComponentRegistry:
    """Singleton registry for managing components used by the Indexers."""

    _instance: Optional["IndexerComponentRegistry"] = None

    def __new__(cls) -> "IndexerComponentRegistry":
        """
        Create or return the singleton instance of the IndexerComponentRegistry.

        This method ensures that only one instance of the IndexerComponentRegistry exists.
        If the instance doesn't exist, it creates one; otherwise, it returns the existing instance.

        Returns:
            IndexerComponentRegistry: The singleton instance of the IndexerComponentRegistry.
        """
        if cls._instance is None:
            cls._instance = super(IndexerComponentRegistry, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """
        Initialize the IndexerComponentRegistry.

        This method initializes the internal dictionaries used to store registered components.
        It also ensures that the initialization only happens once for the singleton instance.
        """
        # Only initialize once for the singleton instance
        if not hasattr(self, "_initialized"):
            self._file_parser: Dict[str, Type[BaseFileParser]] = {}

    def register_file_parser(self, name: str, file_parser: Type[BaseFileParser]) -> None:
        """
        Register a file parser under a given name.

        Args:
            name (str): Name under which the parser should be registered.
            file_parser (Type[BaseFileParser]): The file parser class to register.

        Raises:
            ValueError: If the provided parser is not a valid subclass of BaseFileParser.
        """
        self._validate_component(name, file_parser, BaseFileParser)
        self._file_parser[name] = file_parser
        AppLogger.info("Registered file parser: %s", name)

    def get_file_parser(self, name: str, config: Dict[str, Any]) -> BaseFileParser:
        """
        Retrieve a registered file parser by name and initialize it with the provided config.

        Args:
            name (str): Name of the registered parser.
            config (Dict[str, Any]): Configuration parameters for initializing the parser.

        Returns:
            BaseFileParser: An instance of the requested file parser.

        Raises:
            ValueError: If no parser is registered under the provided name.
        """
        file_parser_cls = self._file_parser.get(name)
        if file_parser_cls:
            AppLogger.debug("Fetching file parser: %s", name)
            return file_parser_cls(**config)

        AppLogger.error("File parser %s not found.", name)
        raise ValueError(f"No file parser registered with name: {name}")

    @staticmethod
    def _validate_component(name: str, component_type: Type[Any], base_type: Type[Any]) -> None:
        """
        Validate that a component is a subclass of its expected base class.

        Args:
            name (str): Name of the component.
            component_type (Type[Any]): The type of the component to validate.
            base_type (Type[Any]): The expected base type of the component.

        Raises:
            ValueError: If the component is not a valid subclass of the expected base type.
        """
        if not issubclass(component_type, base_type):
            raise ValueError(f"Component {name} is not a valid subclass of {base_type.__name__}")
        AppLogger.debug(f"Validated component {name} as subclass of {base_type.__name__}")


# Global instance of the registry for use throughout the application
indexer_component_registry = IndexerComponentRegistry()
