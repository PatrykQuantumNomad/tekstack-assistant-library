"""
Abstract Text Processing Module.

This module provides an abstract base class for text processing. The class defines the
interface for processing text. Implementations should provide mechanisms to process text 
from specific sources, such as files or APIs.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict

import yaml

from .pdf_extractor import PDFTextExtractor
from .registry import text_processing_component_registry
from .semantic_kernel_chunkers import (
    MarkdownLineChunker,
    MarkdownParagraphChunker,
    PlainTextLineChunker,
    PlainTextParagraphChunker,
)
from .text_chunking import FixedSizeTextChunker, OpenAITokenTextChunker
from .text_processing_output import LocalOutputHandler


class BaseTextProcessing(ABC):
    """
    Abstract base class for text processing.

    This class defines the interface for processing text. Concrete implementations
    should provide mechanisms to process text from specific sources, such as files or APIs.
    It also provides utility methods for loading configurations and registering connectors.
    """

    def __init__(self):
        """Initialize text processing by registering necessary connectors."""
        self._register_connectors()

    def _register_connectors(self):
        """
        Register necessary connectors for text extraction, chunking, and output handling.

        This method is meant to be extended in the future if more connectors are added.
        Currently, it registers default connectors for PDF extraction, OpenAI token chunking,
        fixed-size text chunking, and local output handling.
        """
        text_processing_component_registry.register_extractor(
            "nexa_extractor_pdf", PDFTextExtractor
        )
        text_processing_component_registry.register_chunker(
            "nexa_chunker_openai_sentence", OpenAITokenTextChunker
        )
        text_processing_component_registry.register_chunker(
            "nexa_chunker_fixed_text", FixedSizeTextChunker
        )
        text_processing_component_registry.register_output_handler(
            "nexa_output_local", LocalOutputHandler
        )
        text_processing_component_registry.register_chunker(
            "nexa_chunker_plain_text_line", PlainTextLineChunker
        )
        text_processing_component_registry.register_chunker(
            "nexa_chunker_plain_text_paragraph", PlainTextParagraphChunker
        )
        text_processing_component_registry.register_chunker(
            "nexa_chunker_markdown_line", MarkdownLineChunker
        )
        text_processing_component_registry.register_chunker(
            "nexa_chunker_markdown_paragraph", MarkdownParagraphChunker
        )

    @abstractmethod
    def process(self, source: str) -> None:
        """
        Abstract method to process text from a given source.

        Args:
            source (str): The source from which text needs to be processed.

        Raises:
            NotImplementedError: If the method is not implemented in a derived class.
        """
        raise NotImplementedError("Subclasses must implement this method.")

    def load_config(self, file_name: str) -> Dict[str, Any]:
        """
        Load configuration from a YAML file.

        Args:
            file_name (str): The path to the YAML configuration file.

        Returns:
            Dict[str, Any]: A dictionary containing the loaded configuration.

        Raises:
            FileNotFoundError: If the specified file does not exist.
            yaml.YAMLError: If there is an error parsing the YAML file.
        """
        with open(file_name, "r", encoding="utf-8") as config_file:
            return yaml.safe_load(config_file)
