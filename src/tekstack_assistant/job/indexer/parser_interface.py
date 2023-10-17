"""
This module provides the abstract base class for file parsers. These parsers are designed to extract
indexable objects from various file formats. The `BaseFileParser` class serves as the foundation for
specific file parser implementations, ensuring a consistent interface and behavior across different
file types.
"""
from abc import ABC, abstractmethod
from typing import AsyncGenerator, List

from ...model.index import BaseIndex


class BaseFileParser(ABC):
    """
    Abstract base class for asynchronous file parsers.

    This class provides the structure for specific file parser implementations.
    Parsers are responsible for extracting indexable objects from files in an asynchronous manner.
    """

    @abstractmethod
    async def parse(self) -> AsyncGenerator[List[BaseIndex], None]:
        """
        Asynchronously parse the file and yield lists of indexable objects.

        Yields:
            List[BaseIndex]: A list of indexable objects extracted from a portion of the file.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError("Subclasses must implement this method.")
