"""
This module provides functionality for counting the number of tokens in a request.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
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
