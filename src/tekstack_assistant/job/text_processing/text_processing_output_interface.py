"""
Base Output Handler Module

This module provides an abstract base class for output handlers. It defines the interface 
for saving processed text chunks. Concrete implementations should provide mechanisms to 
save the data to specific destinations, such as local storage, cloud storage, or databases.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseOutputHandler(ABC):
    """
    Abstract base class for output handlers.

    This class defines the interface for saving processed text chunks. Concrete implementations
    should provide mechanisms to save the data to specific destinations, such as local storage,
    cloud storage, or databases.

    Methods:
        save: Save the given data to the desired destination.
        generate_unique_filename: Generate a unique filename based on certain criteria.
    """

    @abstractmethod
    def save(self, data: Dict[str, Any]) -> None:
        """
        Save the given data.

        Args:
            data (Dict[str, Any]): The data to save.

        Raises:
            NotImplementedError: If the method is not implemented in a derived class.
        """
        raise NotImplementedError("Subclasses must implement this method.")

    @abstractmethod
    def generate_unique_filename(self, prefix: str = "") -> str:
        """
        Generate a unique filename based on certain criteria.

        This method should be implemented by subclasses to provide a mechanism for generating
        unique filenames. The generated filename can be based on various criteria such as
        timestamps, unique identifiers, or other mechanisms.

        Args:
            prefix (str, optional): A prefix to be added at the beginning of the generated filename.
                Defaults to an empty string.

        Returns:
            str: A unique filename string.

        Raises:
            NotImplementedError: If the method is not implemented by the subclass.
        """
        raise NotImplementedError("Subclasses must implement this method.")
