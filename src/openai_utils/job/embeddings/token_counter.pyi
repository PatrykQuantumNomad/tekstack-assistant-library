from _typeshed import Incomplete
from tiktoken import Encoding as Encoding
from typing import Any

class RequestTokenCounter:
    encoding: Incomplete
    def __init__(self, encoding: Encoding) -> None: ...
    def count_embeddings_request_tokens(self, request_json: dict[str, Any]) -> int: ...
