from _typeshed import Incomplete
from typing import Any, Union

logger: Incomplete

class JSONFileError(Exception):
    def __init__(self, message_format: str, *args: Any) -> None: ...

class JSONFileNotFoundError(JSONFileError):
    def __init__(self, filename: str) -> None: ...

class JSONInvalidError(JSONFileError):
    def __init__(self, filename: str, error: str) -> None: ...

class JSONInvalidEncodingError(JSONFileError):
    def __init__(self, filename: str, error: str) -> None: ...

def load_json_file(filename: str) -> Union[Any, None]: ...
