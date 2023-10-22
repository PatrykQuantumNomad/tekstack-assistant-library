from ..dao.redis_dao_json_async import AsyncJSONRedisDAO as AsyncJSONRedisDAO
from ..exception.custom_exceptions import SlackServiceError as SlackServiceError
from ..model.conversation import Conversation as Conversation, ConversationConfig as ConversationConfig
from ..model.message import Message as Message
from ..util.logger import AppLogger as AppLogger
from datetime import timedelta
from typing import Any, Dict

class RedisManagerService:
    CONVERSATION_EXPIRY: timedelta
    @staticmethod
    async def remove_last_message_from_conversation(redis_dao: AsyncJSONRedisDAO, conversation: Conversation) -> None: ...
    @staticmethod
    async def update_conversation(redis_dao: AsyncJSONRedisDAO, conversation: Conversation, message: Message) -> None: ...
    @staticmethod
    async def process_conversation(redis_dao: AsyncJSONRedisDAO, event_body: Dict[str, Any], prompt: str, system_prompt: str) -> Conversation: ...
