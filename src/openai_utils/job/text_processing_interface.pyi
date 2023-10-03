import abc
from .pdf_extractor import PDFTextExtractor as PDFTextExtractor
from .registry import ConnectorRegistry as ConnectorRegistry
from abc import ABC, abstractmethod

class AbstractTextProcessing(ABC, metaclass=abc.ABCMeta):
    def __init__(self) -> None: ...
    @abstractmethod
    def process(self, source: str) -> None: ...
