import abc
from abc import ABC, abstractmethod
from typing import List

class BaseTextExtractor(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def extract_text(self, file_path: str) -> str: ...
    @property
    @abstractmethod
    def supported_file_types(self) -> List[str]: ...
