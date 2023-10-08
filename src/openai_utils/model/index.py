from abc import ABC
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class BaseIndex(ABC):
    """
    Represents a base indexable object with a unique identifier.

    Attributes:
        index_id (str): Unique identifier for the indexable object.
    """

    index_id: str


@dataclass
class Vector(BaseIndex):
    """
    Represents a vector derived from a piece of text or other data sources,
    extending the base indexable object attributes with vector-specific details.

    Attributes:
        index_id (str): Unique identifier for the vector, inherited from BaseIndex.
        embedding (List[float]): The vector representation in a multi-dimensional space.
        metadata (Dict[str, Any]): Additional contextual information or metadata associated
                                with the vector.
    """

    embedding: List[float]
    metadata: Dict[str, Any]
