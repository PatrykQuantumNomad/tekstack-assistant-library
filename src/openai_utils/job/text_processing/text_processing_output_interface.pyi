import abc
from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseOutputHandler(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def save(self, data: Dict[str, Any]) -> None: ...
    @abstractmethod
    def generate_unique_filename(self, prefix: str = ...) -> str: ...
