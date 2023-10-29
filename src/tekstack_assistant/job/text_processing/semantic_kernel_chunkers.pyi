import abc
from .semantic_kernel_chunker_support import split_markdown_lines as split_markdown_lines, split_markdown_paragraph as split_markdown_paragraph, split_plaintext_lines as split_plaintext_lines, split_plaintext_paragraph as split_plaintext_paragraph
from .text_chunking_interface import BaseTextChunker as BaseTextChunker
from _typeshed import Incomplete
from tiktoken import Encoding as Encoding
from typing import List

class BaseEncodingChunker(BaseTextChunker, metaclass=abc.ABCMeta):
    max_tokens: Incomplete
    encoding: Incomplete
    token_counter: Incomplete
    def __init__(self, encoding: Encoding, max_tokens: int) -> None: ...

class PlainTextLineChunker(BaseEncodingChunker):
    def chunk(self, text: str) -> List[str]: ...

class PlainTextParagraphChunker(BaseEncodingChunker):
    def chunk(self, text: str) -> List[str]: ...

class MarkdownLineChunker(BaseEncodingChunker):
    def chunk(self, text: str) -> List[str]: ...

class MarkdownParagraphChunker(BaseEncodingChunker):
    def chunk(self, text: str) -> List[str]: ...
