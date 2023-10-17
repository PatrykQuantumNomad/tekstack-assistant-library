"""
Base Text Extractor Module

This module defines an abstract base class for text extraction. It provides a blueprint
for all text extraction implementations, ensuring that they all adhere to a consistent
interface. Implementations should subclass `BaseTextExtractor` and provide a concrete
implementation for the `extract_text` method.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from abc import ABC, abstractmethod
from typing import List


class BaseTextExtractor(ABC):
    """
    Abstract base class for text extraction.

    This class provides an interface for text extraction from files. Subclasses should
    provide a concrete implementation for the `extract_text` method to extract text
    from specific file formats.

    Methods:
        extract_text: Extract text from a given file.
    """

    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a given file.

        Args:
            file_path (str): The path to the file from which text needs to be extracted.

        Returns:
            str: Extracted text from the file.

        Raises:
            NotImplementedError: If this method is called on the base class directly or
                if the subclass does not provide a concrete implementation.
        """
        raise NotImplementedError("Subclasses must implement this method.")

    @property
    @abstractmethod
    def supported_file_types(self) -> List[str]:
        """
        List of supported file types for the extractor.

        Returns:
            List[str]: List of supported file extensions.
        """
        pass
