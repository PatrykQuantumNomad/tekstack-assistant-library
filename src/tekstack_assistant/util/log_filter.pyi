import logging
from _typeshed import Incomplete
from typing import List

class SuppressSpecificLogEntries(logging.Filter):
    suppressed_entries: Incomplete
    def __init__(self, suppressed_entries: List[str]) -> None: ...
    def filter(self, record: logging.LogRecord) -> bool: ...
