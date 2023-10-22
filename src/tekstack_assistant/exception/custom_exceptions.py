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

    status_code = 500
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


class BusinessLogicError(Error):
    """Base class for exceptions in business logic."""

    status_code = 400
    description = "A business logic error occurred."


class SlackServiceError(BusinessLogicError):
    """Custom exception for errors during Slack Service operations."""


class SlackMissingEventTypeError(BusinessLogicError):
    """Exception raised when the event type is missing in the payload."""


class InvalidJsonDataError(BusinessLogicError):
    """Exception raised when the JSON data is invalid."""


class CommandExecutionError(BusinessLogicError):
    """Custom exception for command execution errors."""


class InvalidChatCompletionError(Error):
    """Custom exception for invalid chat completion errors."""


class InvalidCompletionError(Error):
    """Custom exception for invalid completion errors."""


class IndexingError(Error):
    """Raised when there's an error during the indexing process."""
