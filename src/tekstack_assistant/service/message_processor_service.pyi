from ..dao.redis_dao_json import JSONRedisDAO as JSONRedisDAO
from ..flask.utils.flask_logger_config import FlaskLoggerConfig as FlaskLoggerConfig
from ..model.conversation import Conversation as Conversation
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
    def invalid_block(redis_dao: JSONRedisDAO, conversation: Conversation, response: str) -> list[dict[str, Any]]: ...
