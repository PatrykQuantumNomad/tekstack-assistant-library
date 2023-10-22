from ..dao.redis_dao_json import JSONRedisDAO as JSONRedisDAO
from ..exception.custom_exceptions import SlackServiceError as SlackServiceError
from ..model.conversation import Conversation as Conversation, ConversationConfig as ConversationConfig
from ..model.message import Message as Message
from ..model.slack.events import EventPayload as EventPayload
from datetime import timedelta

class RedisManagerService:
    CONVERSATION_EXPIRY: timedelta
    @staticmethod
    def remove_last_message_from_conversation(redis_dao: JSONRedisDAO, conversation: Conversation) -> None: ...
    @staticmethod
    def update_conversation(redis_dao: JSONRedisDAO, conversation: Conversation, message: Message) -> None: ...
    @staticmethod
    def process_conversation(redis_dao: JSONRedisDAO, event_payload: EventPayload, prompt: str, system_prompt: str) -> Conversation: ...
