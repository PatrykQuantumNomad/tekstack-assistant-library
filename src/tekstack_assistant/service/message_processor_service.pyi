from ..dao.redis_dao_json_async import AsyncJSONRedisDAO as AsyncJSONRedisDAO
from ..model.conversation import Conversation as Conversation
from ..util.logger import AppLogger as AppLogger
from .redis_manager_service import RedisManagerService as RedisManagerService
from typing import Any

class MessageProcessorService:
    BUTTON_APPROVE_ID: str
    BUTTON_REJECT_ID: str
    @staticmethod
    def create_state_change_blocks(content: str, remove_actions: bool = ...) -> list[dict[str, Any]]: ...
    @staticmethod
    def split_text_into_blocks(text: str, max_chars: int) -> list[str]: ...
    @staticmethod
    async def invalid_block(redis_dao: AsyncJSONRedisDAO, conversation: Conversation, response: str) -> list[dict[str, Any]]: ...
