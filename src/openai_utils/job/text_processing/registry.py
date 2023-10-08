"""
Component Registry Module

This module provides a registry for text processing components. It allows users to register
their custom component implementations and retrieve them by name. The registry ensures that
all registered components adhere to their expected interfaces.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import Any, Dict, Optional, Type

from ...util.logger import AppLogger
from .text_chunking_interface import BaseTextChunker
from .text_extraction_interface import BaseTextExtractor
from .text_processing_output_interface import BaseOutputHandler


class TextProcessingComponentRegistry:
    """
    A registry for text processing components.

    This class provides methods to register custom component implementations and retrieve them
    by name. It ensures that all registered components adhere to their expected interfaces.
    """

    _instance: Optional["TextProcessingComponentRegistry"] = None

    def __new__(cls) -> "TextProcessingComponentRegistry":
        """
        Create or return the singleton instance of TextProcessingComponentRegistry.

        This method ensures that only one instance of the TextProcessingComponentRegistry class
        is created. If an instance already exists, it returns that instance.

        Returns:
            TextProcessingComponentRegistry: The singleton instance of the class.
        """
        if cls._instance is None:
            cls._instance = super(TextProcessingComponentRegistry, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """
        Initialize the singleton instance of TextProcessingComponentRegistry.

        This method initializes the dictionaries used to store registered components.
        It ensures that the initialization only happens once for the singleton instance.
        """
        # Only initialize once for the singleton instance
        if not hasattr(self, "_initialized"):
            self._extractors: Dict[str, Type[BaseTextExtractor]] = {}
            self._chunkers: Dict[str, Type[BaseTextChunker]] = {}
            self._output_handlers: Dict[str, Type[BaseOutputHandler]] = {}
            self._initialized = True

    def register_extractor(self, name: str, extractor_type: Type[BaseTextExtractor]) -> None:
        """
        Register a new text extractor.

        Args:
            name (str): The name to associate with the extractor class.
            extractor_type (Type[BaseTextExtractor]): The extractor class to register.

        Raises:
            ValueError: If the provided extractor class does not inherit from BaseTextExtractor.
        """
        self._validate_component(name, extractor_type, BaseTextExtractor)
        self._extractors[name] = extractor_type
        AppLogger.info("Registered extractor: %s", name)

    def register_chunker(self, name: str, chunker_type: Type[BaseTextChunker]) -> None:
        """
        Register a new text chunker.

        Args:
            name (str): The name to associate with the chunker class.
            chunker_type (Type[BaseTextChunker]): The chunker class to register.

        Raises:
            ValueError: If the provided chunker class does not inherit from BaseTextChunker.
        """
        self._validate_component(name, chunker_type, BaseTextChunker)
        self._chunkers[name] = chunker_type
        AppLogger.info("Registered chunker: %s", name)

    def register_output_handler(self, name: str, handler_type: Type[BaseOutputHandler]) -> None:
        """
        Register a new output handler.

        Args:
            name (str): The name to associate with the output handler class.
            handler_type (Type[BaseOutputHandler]): The output handler class to register.

        Raises:
            ValueError: If the provided output handler class does not inherit
                from BaseOutputHandler.
        """
        self._validate_component(name, handler_type, BaseOutputHandler)
        self._output_handlers[name] = handler_type
        AppLogger.info("Registered output handler: %s", name)

    def get_extractor(self, name: str, config: Dict[str, Any]) -> BaseTextExtractor:
        """
        Retrieve and instantiate a registered text extractor by name
        with the provided configuration.

        Args:
            name (str): The name of the text extractor to retrieve.
            config (Dict[str, Any]): Config that is passed to the constructor.

        Returns:
            BaseTextExtractor: An instance of the requested text extractor initialized
                with the provided configuration.

        Raises:
            ValueError: If no text extractor is registered with the given name.
        """
        extractor_cls = self._extractors.get(name)
        if extractor_cls:
            AppLogger.debug("Fetching extractor: %s", name)
            return extractor_cls(**config)

        AppLogger.error("Extractor %s not found.", name)
        raise ValueError(f"No text extractor registered with name: {name}")

    def get_chunker(self, name: str, config: Dict[str, Any]) -> BaseTextChunker:
        """
        Retrieve and instantiate a registered text chunker by name
        with the provided configuration.

        Args:
            name (str): The name of the text chunker to retrieve.
            config(Dict[str, Any]): Config that is passed to constructor.

        Returns:
            BaseTextChunker: An instance of the requested text chunker initialized
                with the provided configuration.

        Raises:
            ValueError: If no text chunker is registered with the given name.
        """
        chunker_cls = self._chunkers.get(name)
        if chunker_cls:
            AppLogger.debug("Fetching chunker: %s", name)
            return chunker_cls(**config)

        AppLogger.error("Chunker %s not found.", name)
        raise ValueError(f"No text chunker registered with name: {name}")

    def get_output_handler(self, name: str, config: Dict[str, Any]) -> BaseOutputHandler:
        """
        Retrieve and instantiate a registered output handler by name
        with the provided configuration.

        Args:
            name (str): The name of the output handler to retrieve.
            config (Dict[str, Any]): Config that is passed to the constructor.

        Returns:
            BaseOutputHandler: An instance of the requested output handler initialized
            with the provided configuration.

        Raises:
            ValueError: If no output handler is registered with the given name.
        """
        output_handler_cls = self._output_handlers.get(name)
        if output_handler_cls:
            AppLogger.debug("Fetching output handler: %s", name)
            return output_handler_cls(**config)

        AppLogger.error("Output handler %s not found.", name)
        raise ValueError(f"No output handler registered with name: {name}")

    @staticmethod
    def _validate_component(name: str, component_type: Type[Any], base_type: Type[Any]) -> None:
        """Validate that a component is a subclass of its expected base class."""
        if not issubclass(component_type, base_type):
            raise ValueError(f"Component {name} is not a valid subclass of {base_type.__name__}")
        AppLogger.debug(f"Validated component {name} as subclass of {base_type.__name__}")


# Global instance of the registry for use throughout the application
text_processing_component_registry = TextProcessingComponentRegistry()
