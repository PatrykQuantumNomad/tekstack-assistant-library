import abc
from abc import ABC, abstractmethod
from typing import List

class BaseTextChunker(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def chunk(self, text: str) -> List[str]: ...
