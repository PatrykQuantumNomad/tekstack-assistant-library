"""
Test Module for OpenAITokenTextChunker

This module contains unit tests for the OpenAITokenTextChunker class,
which is responsible for chunking text based on token count using
the OpenAI tokenization method.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import pytest
import tiktoken
from tiktoken import Encoding

from src.tekstack_assistant.job.text_processing.text_chunking import OpenAITokenTextChunker


@pytest.fixture
def chunker() -> OpenAITokenTextChunker:
    """
    Pytest fixture to provide an instance of OpenAITokenTextChunker for testing.

    Returns:
        OpenAITokenTextChunker: An instance of the chunker with a specified encoding and chunk size.
    """
    encoding: Encoding = tiktoken.get_encoding("cl100k_base")
    return OpenAITokenTextChunker(encoding, 10)


def test_chunker_basic(chunker: OpenAITokenTextChunker):
    """
    Test basic chunking functionality.

    This test checks if the chunker correctly divides a text with two sentences into two chunks.
    """
    text = "This is a simple test. It has two sentences."
    chunks = chunker.chunk(text)

    assert len(chunks) == 2
    assert chunks[0] == "This is a simple test."
    assert chunks[1] == "It has two sentences."


def test_chunker_no_sentences(chunker: OpenAITokenTextChunker):
    """
    Test chunking with no sentences.

    This test checks if the chunker divides a text without any punctuation based on token count.
    """
    text = "This is a test without any full stops or newlines"
    chunks = chunker.chunk(text)

    # Tokenize each chunk to get the number of tokens
    token_counts = [len(chunker.encoding.encode(chunk)) for chunk in chunks]

    assert len(chunks) == 2
    assert all(count <= 10 for count in token_counts)


def test_chunker_with_newlines(chunker: OpenAITokenTextChunker):
    """
    Test chunking with newlines in the text.

    This test checks if the chunker divides a text with newlines and full stops correctly.
    """
    text = "This is a test.\nIt has a newline and a full stop.\nAnother line here."
    chunks = chunker.chunk(text)

    # Tokenize each chunk to get the number of tokens
    token_counts = [len(chunker.encoding.encode(chunk)) for chunk in chunks]

    assert len(chunks) == 3
    assert all(count <= 10 for count in token_counts)
    assert chunks[0] == "This is a test."
    assert chunks[1] == "It has a newline and a full stop."
    assert chunks[2] == "Another line here."


def test_chunker_empty_text(chunker: OpenAITokenTextChunker):
    """
    Test chunking with empty text.

    This test checks if the chunker returns an empty list when provided with an empty text.
    """
    text = ""
    chunks = chunker.chunk(text)

    assert len(chunks) == 0


def test_chunker_long_text_no_punctuation(chunker: OpenAITokenTextChunker):
    """
    Test chunking with a long text without any punctuation.

    This test checks if the chunker divides a long text without
    any punctuation based on token count.
    """
    text = "This is a very long text without any punctuation " * 1000  # This will be a long string
    chunks = chunker.chunk(text)

    # Tokenize each chunk to get the number of tokens
    token_counts = [len(chunker.encoding.encode(chunk)) for chunk in chunks]

    assert all(count <= 12 for count in token_counts)
