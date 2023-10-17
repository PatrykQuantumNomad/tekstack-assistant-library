import abc
from ...model.index import BaseIndex as BaseIndex
from abc import ABC, abstractmethod
from typing import AsyncGenerator, List

class BaseFileParser(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    async def parse(self) -> AsyncGenerator[List[BaseIndex], None]: ...
