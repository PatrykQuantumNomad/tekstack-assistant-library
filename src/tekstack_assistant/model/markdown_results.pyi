from _typeshed import Incomplete
from typing import Any, Tuple

class MarkdownTable:
    headers: Incomplete
    rows: Incomplete
    def __init__(self, headers: list[str], rows: list[Tuple[Any, ...]]) -> None: ...
    def __eq__(self, other: MarkdownTable) -> bool: ...

class MarkdownList:
    headers: Incomplete
    rows: Incomplete
    def __init__(self, headers: list[str], rows: list[Tuple[Any, ...]]) -> None: ...
    def __eq__(self, other: MarkdownList) -> bool: ...
