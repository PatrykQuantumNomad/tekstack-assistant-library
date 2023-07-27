from .logger import AppLogger as AppLogger
from typing import Any, Callable

def retry_configurable() -> Callable[..., Any]: ...
