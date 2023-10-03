"""
Base Text Chunker Module

This module provides an abstract base class for text chunkers. It defines the standard interface
for chunking text into smaller segments. Implementations should extend this class and provide 
specific chunking strategies.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from abc import ABC, abstractmethod
from typing import List


class BaseTextChunker(ABC):
    """
    Abstract base class for text chunkers.

    This class defines the interface for chunking text. Concrete implementations
    should provide specific mechanisms to chunk the text based on their strategy.

    Attributes:
        None

    Methods:
        chunk: Split the text based on a specific chunking strategy.
    """

    @abstractmethod
    def chunk(self, text: str) -> List[str]:
        """
        Split the text based on a specific chunking strategy.

        Args:
            text (str): The text to be chunked.

        Returns:
            List[str]: A list of text chunks.
        """
        raise NotImplementedError("Subclasses must implement this method.")
