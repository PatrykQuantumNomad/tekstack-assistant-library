"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description:
Custom exception classes for the project.
"""
from typing import Optional


class Error(Exception):
    """Base class for other exceptions"""

    description = "An unexpected error occurred."

    def __init__(self, *args: object, description: Optional[str] = None) -> None:
        """Initialize Error instance.

        Allows for a custom description that describes the error.

        Args:
            *args: Variable length argument list.
            description: An optional custom description of the error.
        """
        super().__init__(*args)
        if description is not None:
            self.description = description


class InvalidChatCompletionError(Error):
    """Custom exception for invalid chat completion errors."""


class InvalidCompletionError(Error):
    """Custom exception for invalid completion errors."""


class IndexingError(Error):
    """Raised when there's an error during the indexing process."""
