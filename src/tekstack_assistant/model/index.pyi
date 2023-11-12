from abc import ABC
from dataclasses import dataclass
from typing import Any, Dict, List

@dataclass
class BaseIndex(ABC):
    index_id: str
    def __init__(self, index_id) -> None: ...

@dataclass
class Vector(BaseIndex):
    embedding: List[float]
    metadata: Dict[str, Any]
    def __init__(self, index_id, embedding, metadata) -> None: ...
