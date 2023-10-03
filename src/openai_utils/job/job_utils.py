"""
Utility function and class to support the processing jobs.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import os
from dataclasses import dataclass
from typing import Any, Optional, Union

import textract
from aiohttp import ClientResponseError
from aiolimiter import AsyncLimiter

from ..util.logger import AppLogger


class TokenLimiter(AsyncLimiter):
    """A class used to limit the number of tokens that can be used per minute.

    This class extends the AsyncLimiter class from the aiolimiter library.
    It overrides the acquire_tokens method to allow acquiring a specified number of tokens.
    It also overrides the __aexit__ method to prevent the limiter from being released
    when exiting the context manager.

    Attributes:
        _max_rate (int): The maximum number of tokens that can be used per minute.
        _time_period (int): The time period for the rate limit, in seconds.

    Methods:
        acquire_tokens(count: int): Acquire a specified number of tokens.
    """

    async def acquire_tokens(self, count: int = 1) -> None:
        """Acquire a specified number of tokens.

        This method overrides the acquire method from the AsyncLimiter class.
        It allows acquiring a specified number of tokens, instead of just one.

        Args:
            count (int): The number of tokens to acquire. Defaults to 1.

        Raises:
            asyncio.queues.QueueFull: If the limiter is full and cannot acquire any more tokens.
        """
        if count < 0:
            raise ValueError("Can't acquire negative number of tokens.")
        for _ in range(count):
            await super().acquire()

    async def __aexit__(self, *args: Any):
        """Override the __aexit__ method to prevent the limiter from being released.

        This method is called when exiting the context manager. By default,
        the AsyncLimiter class releases the limiter when exiting the context manager.
        This method overrides it to prevent the limiter from being released.

        Args:
            *args (Any): Additional arguments. Not used in this method.
        """
        pass


class CustomClientResponseError(ClientResponseError):
    """A custom exception class for handling HTTP response errors.

    This class extends the ClientResponseError class from the aiohttp library.
    It adds an additional attribute, response_data, which contains the data
    from the HTTP response.

    Attributes:
        response_data (Optional[Union[str, dict[str, Any]]]): The data from the HTTP response.

    Methods:
        __init__(*args, response_data, **kwargs): Initialize the exception with the response data.
    """

    def __init__(
        self, *args: Any, response_data: Optional[Union[str, dict[str, Any]]] = None, **kwargs: Any
    ):
        """Initialize the exception with the response data.

        This method overrides the __init__ method from the ClientResponseError class.
        It adds an additional argument, response_data, which contains the data from
        the HTTP response.

        Args:
            *args (Any): Additional positional arguments. Passed to the superclass.
            response_data (Optional[Union[str, dict[str, Any]]]): The data from the HTTP response.
                Defaults to None.
            **kwargs (Any): Additional keyword arguments. Passed to the superclass.
        """
        super().__init__(*args, **kwargs)
        self.response_data: Optional[Union[str, dict[str, Any]]] = response_data
