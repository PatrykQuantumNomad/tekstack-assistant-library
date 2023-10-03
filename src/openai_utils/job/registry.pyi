from ..util.logger import AppLogger as AppLogger
from .text_extraction_interface import BaseTextExtractor as BaseTextExtractor
from typing import Optional, Type

class ConnectorRegistry:
    @classmethod
    def register_connector(cls, name: str, connector_cls: Type[BaseTextExtractor]) -> None: ...
    @classmethod
    def get_connector(cls, name: str) -> Optional[Type[BaseTextExtractor]]: ...
