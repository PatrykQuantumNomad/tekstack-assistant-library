from _typeshed import Incomplete
from typing import Any

class Message:
    role: Incomplete
    content: Incomplete
    order: Incomplete
    def __init__(self, role: str, content: str, order: int = ...) -> None: ...
    def to_dict(self, include_order: bool = ...) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Message: ...
