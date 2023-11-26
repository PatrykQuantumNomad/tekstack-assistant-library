from ..util.logger import AppLogger as AppLogger
from slack_bolt.async_app import AsyncSay as AsyncSay
from typing import Any, Awaitable, Callable, Dict

class MiddlewareCommonService:
    @staticmethod
    async def log_request_middleware(body: Dict[str, Any], next_: Callable[[], Awaitable[None]]): ...
    @staticmethod
    async def global_error_handler(error: Exception, body: Dict[str, Any], say: AsyncSay): ...
