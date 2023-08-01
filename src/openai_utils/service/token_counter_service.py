"""
This module provides functionality for counting the number of tokens in a request.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import re
from typing import Any, Union

from tiktoken import Encoding


class RequestTokenCounter:
    """
    A class used to count the number of tokens in an API request.

    Attributes:
        encoding (Encoding): The Encoding object from tiktoken used to count tokens.
    """

    def __init__(self, encoding: Encoding) -> None:
        """Initializes a RequestTokenCounter with the given encoding."""
        self.encoding: Encoding = encoding

    def api_endpoint_from_url(self, request_url: str) -> str:
        """
        Extract the API endpoint from the request URL.

        Args:
            request_url (str): The URL from which to extract the API endpoint.

        Returns:
            str: The extracted API endpoint.

        Raises:
            ValueError: If the API endpoint could not be extracted from the URL.
        """
        match = re.search("^https://[^/]+/v\\d+/(.+)$", request_url)
        if match is None:
            raise ValueError(f"Could not extract API endpoint from URL: {request_url}")
        return match[1]

    def count_tokens_in_request(self, request_json: dict[str, Any], request_url: str) -> int:
        """
        Count the number of tokens in the given API request.

        Args:
            request_json (dict[str, Any]): The JSON request.
            request_url (str): The URL of the API request.

        Returns:
            int: The number of tokens in the API request.

        Raises:
            NotImplementedError: If the API endpoint is not supported.
        """
        api_endpoint = self.api_endpoint_from_url(request_url)

        # if the request is an embeddings request, count the tokens accordingly
        if api_endpoint == "embeddings":
            return self.count_embeddings_request_tokens(request_json)

        # for other requests, raise an error
        else:
            raise NotImplementedError(f'API endpoint "{api_endpoint}" not supported yet.')

    def count_embeddings_request_tokens(self, request_json: dict[str, Any]) -> int:
        """
        Count the number of tokens in an embeddings request.

        Args:
            request_json (dict[str, Any]): The JSON request.

        Returns:
            int: The total number of tokens in the request.

        Raises:
            TypeError: If the "inputs" field in the request is not a string or a list of strings.
        """
        text: Union[str, list[str]] = request_json["input"]
        if isinstance(text, str):  # single input
            num_tokens = len(self.encoding.encode(text))
        elif isinstance(text, list):  # multiple inputs
            num_tokens = sum([len(self.encoding.encode(i)) for i in text])
        else:
            raise TypeError(
                'Expecting either string or list of strings for "inputs" field in embedding request'
            )

        return num_tokens
