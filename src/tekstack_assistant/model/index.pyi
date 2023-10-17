from abc import ABC
from typing import Any, Dict, List

class BaseIndex(ABC):
    index_id: str
    def __init__(self, index_id) -> None: ...

class Vector(BaseIndex):
    embedding: List[float]
    metadata: Dict[str, Any]
    def __init__(self, index_id, embedding, metadata) -> None: ...
