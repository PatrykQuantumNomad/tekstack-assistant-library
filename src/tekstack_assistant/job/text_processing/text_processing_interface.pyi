import abc
from .pdf_extractor import PDFTextExtractor as PDFTextExtractor
from .registry import text_processing_component_registry as text_processing_component_registry
from .semantic_kernel_chunkers import MarkdownLineChunker as MarkdownLineChunker, MarkdownParagraphChunker as MarkdownParagraphChunker, PlainTextLineChunker as PlainTextLineChunker, PlainTextParagraphChunker as PlainTextParagraphChunker
from .text_chunking import FixedSizeTextChunker as FixedSizeTextChunker, OpenAITokenTextChunker as OpenAITokenTextChunker
from .text_processing_output import LocalOutputHandler as LocalOutputHandler
from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseTextProcessing(ABC, metaclass=abc.ABCMeta):
    def __init__(self) -> None: ...
    @abstractmethod
    def process(self, source: str) -> None: ...
    def load_config(self, file_name: str) -> Dict[str, Any]: ...
