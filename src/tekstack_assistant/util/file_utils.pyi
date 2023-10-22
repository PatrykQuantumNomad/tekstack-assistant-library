from ..exception.custom_exceptions import JSONFileError as JSONFileError, JSONFileNotFoundError as JSONFileNotFoundError, JSONInvalidEncodingError as JSONInvalidEncodingError, JSONInvalidError as JSONInvalidError
from typing import Any, Union

def load_json_file(filename: str) -> Union[Any, None]: ...
