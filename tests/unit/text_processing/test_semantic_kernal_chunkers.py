"""
Unit test for the sematic kernel chunkers.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import tiktoken

from src.tekstack_assistant.job.text_processing.semantic_kernel_chunkers import (
    MarkdownLineChunker,
    MarkdownParagraphChunker,
    PlainTextLineChunker,
    PlainTextParagraphChunker,
)

ENCODING = tiktoken.get_encoding("cl100k_base")


def test_plain_text_line_chunker():
    """Test plain text line chunker."""
    chunker = PlainTextLineChunker(ENCODING, 5)
    text = "This is a test. It should split here."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "This is a test."
    assert chunks[1] == "It should split here."


def test_plain_text_paragraph_chunker():
    """Test plain text paragraph chunker."""
    chunker = PlainTextParagraphChunker(ENCODING, 5)
    text = "This is a test. It should split here."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "This is a test."
    assert chunks[1] == "It should split here."


def test_markdown_line_chunker():
    """Test markdown line chunker."""
    chunker = MarkdownLineChunker(ENCODING, 5)
    text = "This is a test. It should split here."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "This is a test."
    assert chunks[1] == "It should split here."


def test_markdown_paragraph_chunker():
    """Test markdown paragraph chunker."""
    chunker = MarkdownParagraphChunker(ENCODING, 5)
    text = "This is a test. It should split here."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "This is a test."
    assert chunks[1] == "It should split here."


def test_plain_text_line_chunker_empty_string():
    """Test plain text line chunker with an empty string."""
    chunker = PlainTextLineChunker(ENCODING, 5)
    text = ""
    chunks = chunker.chunk(text)
    assert len(chunks) == 0


def test_plain_text_line_chunker_no_punctuation():
    """Test plain text line chunker with a string without punctuation."""
    chunker = PlainTextLineChunker(ENCODING, 5)
    text = "This is a test without punctuation"
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "This is a test"
    assert chunks[1] == "without punctuation"


def test_markdown_line_chunker_with_headers():
    """Test markdown line chunker with headers."""
    chunker = MarkdownLineChunker(ENCODING, 5)
    text = "# This is a header  This is some text."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "# This is a header"
    assert chunks[1] == "This is some text."


def test_plain_text_paragraph_chunker_long_text():
    """Test plain text paragraph chunker with a longer text."""
    chunker = PlainTextParagraphChunker(ENCODING, 20)
    text = (
        "This is a longer test. It has multiple sentences. "
        "The goal is to see how the chunker handles it. Let's see the result."
    )
    chunks = chunker.chunk(text)
    assert len(chunks) == 2


def test_markdown_paragraph_chunker_code_block():
    """Test markdown paragraph chunker with a code block."""
    chunker = MarkdownParagraphChunker(ENCODING, 10)
    text = "```\nThis is a code block.\nIt has multiple lines.\n```"
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "```\nThis is a code block."
    assert chunks[1] == "It has multiple lines.\n```"


def test_plain_text_line_chunker_max_tokens():
    """Test plain text line chunker with max tokens."""
    chunker = PlainTextLineChunker(ENCODING, 5)
    text = "This is a very long sentence without any punctuation"
    chunks = chunker.chunk(text)
    assert len(chunks) == 3
    assert chunks[0] == "This is a very"
    assert chunks[1] == "long sentence"
    assert chunks[2] == "without any punctuation"


def test_plain_text_paragraph_chunker_multiple_paragraphs():
    """Test plain text paragraph chunker with multiple paragraphs."""
    chunker = PlainTextParagraphChunker(ENCODING, 20)
    text = (
        "This is the first paragraph. It's quite short.\n\n"
        "This is the second paragraph. It's a bit longer than the first one."
    )
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "This is the first paragraph. It's quite short."
    assert chunks[1] == "This is the second paragraph. It's a bit longer than the first one."


def test_markdown_paragraph_chunker_list_items():
    """Test markdown paragraph chunker with list items."""
    chunker = MarkdownParagraphChunker(ENCODING, 15)
    text = "- First item in the list is long.\n" "- Second item is even longer than the first."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "- First item in the list is long."
    assert chunks[1] == "- Second item is even longer than the first."


def test_markdown_line_chunker_bold_text():
    """Test markdown line chunker with bold text."""
    chunker = MarkdownLineChunker(ENCODING, 10)
    text = "** This is bold text.** Regular text follows."
    chunks = chunker.chunk(text)
    assert len(chunks) == 2
    assert chunks[0] == "** This is bold text."
    assert chunks[1] == "** Regular text follows."
