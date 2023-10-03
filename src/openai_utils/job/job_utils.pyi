from ..util.logger import AppLogger as AppLogger
from _typeshed import Incomplete
from aiohttp import ClientResponseError
from aiolimiter import AsyncLimiter
from dataclasses import dataclass as dataclass
from typing import Any, Optional, Union

class TokenLimiter(AsyncLimiter):
    async def acquire_tokens(self, count: int = ...) -> None: ...
    async def __aexit__(self, *args: Any): ...

class CustomClientResponseError(ClientResponseError):
    response_data: Incomplete
    def __init__(self, *args: Any, response_data: Optional[Union[str, dict[str, Any]]] = ..., **kwargs: Any) -> None: ...
