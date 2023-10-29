"""
This module provides a set of chunkers that split text into smaller chunks
based on various strategies. The chunkers can handle both plain text
and markdown text, and they can split text into lines or paragraphs.
The module also includes an adaptive chunker that adjusts its strategy based
on the resulting chunk length.

Available Chunkers:
- PlainTextLineChunker: Splits plain text into lines.
- PlainTextParagraphChunker: Splits plain text into paragraphs.
- MarkdownLineChunker: Splits markdown text into lines.
- MarkdownParagraphChunker: Splits markdown text into paragraphs.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import List

from tiktoken import Encoding

from .semantic_kernel_chunker_support import (
    split_markdown_lines,
    split_markdown_paragraph,
    split_plaintext_lines,
    split_plaintext_paragraph,
)
from .text_chunking_interface import BaseTextChunker


class BaseEncodingChunker(BaseTextChunker):
    """
    Base chunker that provides common functionality for token counting using an encoding.

    Attributes:
        encoding (Encoding): The encoding method used to tokenize the text.
        max_tokens (int): Maximum number of tokens allowed per chunk.
    """

    def __init__(self, encoding: Encoding, max_tokens: int):
        self.max_tokens = max_tokens
        self.encoding = encoding

        # Define the closure here
        def token_counter_closure(text: str) -> int:
            tokens = self.encoding.encode(text)
            return len(tokens)

        self.token_counter = token_counter_closure


class PlainTextLineChunker(BaseEncodingChunker):
    """Chunker that splits plain text into lines based on token count."""

    def chunk(self, text: str) -> List[str]:
        """
        Splits the given plain text into lines based on token count.

        Args:
            text (str): The text to be chunked.

        Returns:
            List[str]: A list of text chunks.
        """
        return split_plaintext_lines(text, self.max_tokens, token_counter=self.token_counter)


class PlainTextParagraphChunker(BaseEncodingChunker):
    """Chunker that splits plain text into paragraphs based on token count."""

    def chunk(self, text: str) -> List[str]:
        """
        Splits the given plain text into paragraphs based on token count.

        Args:
            text (str): The text to be chunked.

        Returns:
            List[str]: A list of text chunks.
        """
        lines = split_plaintext_lines(text, self.max_tokens, token_counter=self.token_counter)
        return split_plaintext_paragraph(lines, self.max_tokens, token_counter=self.token_counter)


class MarkdownLineChunker(BaseEncodingChunker):
    """Chunker that splits markdown text into lines based on token count."""

    def chunk(self, text: str) -> List[str]:
        """
        Splits the given markdown text into lines based on token count.

        Args:
            text (str): The text to be chunked.

        Returns:
            List[str]: A list of text chunks.
        """
        return split_markdown_lines(text, self.max_tokens, token_counter=self.token_counter)


class MarkdownParagraphChunker(BaseEncodingChunker):
    """Chunker that splits markdown text into paragraphs based on token count."""

    def chunk(self, text: str) -> List[str]:
        """
        Splits the given markdown text into paragraphs based on token count.

        Args:
            text (str): The text to be chunked.

        Returns:
            List[str]: A list of text chunks.
        """
        lines = split_markdown_lines(text, self.max_tokens, token_counter=self.token_counter)
        return split_markdown_paragraph(lines, self.max_tokens, token_counter=self.token_counter)
