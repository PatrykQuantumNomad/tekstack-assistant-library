"""
This module provides a utility classes for chunking text into smaller pieces.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import Any, Generator, List

import tiktoken
from tiktoken import Encoding

from .text_chunking_interface import BaseTextChunker


class FixedSizeTextChunker(BaseTextChunker):
    """
    A utility class for chunking text into fixed-size pieces.

    This class provides a method to split a given text into chunks of a specified size. This
    can be useful for processing or analyzing large texts in manageable pieces.

    Attributes:
        chunk_size (int): The size of each chunk.
    """

    def __init__(self, chunk_size: int) -> None:
        """
        Initialize the FixedSizeTextChunker with a specified chunk size.

        Args:
            chunk_size (int): The size of each chunk.
        """
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> List[str]:
        """
        Split the text into chunks of the specified size.

        Args:
            text (str): The text to be chunked.

        Returns:
            List[str]: A list of text chunks.
        """
        return [text[i : i + self.chunk_size] for i in range(0, len(text), self.chunk_size)]


class OpenAITokenTextChunker(BaseTextChunker):
    """
    A text chunker that divides text based on token count.

    This chunker uses the OpenAI tokenization method to divide text into chunks of a specified
    token count. It tries to maintain sentence coherence by looking for sentence endings
    within a chunk.

    Attributes:
        encoding (Encoding): The encoding method used for tokenization.
        chunk_size (int): The desired number of tokens in each chunk.
    """

    def __init__(self, encoding: Encoding, chunk_size: int) -> None:
        """
        Initialize the OpenAITokenTextChunker with a specified encoding and chunk size.

        Args:
            encoding (Encoding): The encoding method used for tokenization.
            chunk_size (int): The desired number of tokens in each chunk.
        """
        self.encoding = encoding
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> List[str]:
        """
        Divide the text into chunks based on token count.

        Args:
            text (str): The input text to chunk.

        Returns:
            List[str]: A list of text chunks.
        """
        # Break the tokenized text into chunks
        token_chunks: list[list[int]] = list(self.chunks(text))

        # Decode the token chunks back into text chunks
        return self.decode_chunks(token_chunks)

    def decode_chunks(self, token_chunks: list[list[int]]) -> list[str]:
        """
        Decode chunks of tokens into readable text strings.

        This method iterates through a list of token chunks, each of which represents
        a portion of the original text, and decodes them back into readable strings
        using the specified encoding method.

        Args:
            token_chunks (list[list[int]]): A list of token chunks, where each chunk
                is a list of integer tokens representing a portion of the original text.
            encoding (Encoding): The encoding method used to decode the tokens.

        Returns:
            list[str]: A list of strings where each string corresponds to the decoded
                text from each chunk of tokens.
        """
        # strip any leading or trailing whitespace - This process changes the string and
        # will increase the token count for the shorter string.
        return [self.encoding.decode(chunk).strip() for chunk in token_chunks]

    def chunks(self, text: str) -> Generator[List[int], Any, None]:
        """
        Yield successive chunks from the text.

        This method tokenizes the text, then splits it into chunks based on the
        provided chunk size. It tries to identify chunks that end with a full stop
        or a newline character, maintaining sentence coherence whenever possible.
        If no suitable sentence ending is found within a specific range, it defaults
        to the specified chunk size.

        Args:
            text (str): The input text to chunk.
            chunk_size (int): The desired size of each chunk.
            encoding (Encoding): The encoding method used to tokenize the text.

        Yields:
            Generator[List[int], Any, None]: The next chunk of tokens.
        """

        # Tokenize the input text
        tokens = self.encoding.encode(text)
        i = 0

        sentence_endings = [".", "\n", "!", "?", "..."]

        while i < len(tokens):
            # Set the end of the chunk to the maximum chunk size or the end of the text
            j = min(i + self.chunk_size, len(tokens))

            # Find the nearest end of sentence within the chunk
            while j > i:
                chunk = self.encoding.decode(tokens[i:j])
                if any(chunk.endswith(ending) for ending in sentence_endings):
                    break
                j -= 1

            # If no end of sentence found, use the chunk size
            if j == i:
                j = min(i + self.chunk_size, len(tokens))

            yield tokens[i:j]
            i = j
