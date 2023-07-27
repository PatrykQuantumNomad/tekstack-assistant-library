from ..exception.custom_exceptions import InvalidChatCompletionError as InvalidChatCompletionError, InvalidCompletionError as InvalidCompletionError
from ..model.message import Message as Message
from ..util.connection import retry_configurable as retry_configurable
from ..util.logger import AppLogger as AppLogger
from openai.openai_object import OpenAIObject as OpenAIObject
from typing import Any, Optional

class OpenAIService:
    @staticmethod
    def set_params(model: str, api_key: Optional[str] = ..., suffix: Optional[str] = ..., max_tokens: int = ..., temperature: float = ..., top_p: float = ..., n: int = ..., stream: Optional[bool] = ..., logprobs: Optional[int] = ..., echo: Optional[bool] = ..., stop: Optional[str] = ..., presence_penalty: Optional[float] = ..., frequency_penalty: Optional[float] = ..., best_of: Optional[int] = ..., logit_bias: Optional[dict[str, int]] = ...) -> dict[str, Any]: ...
    @staticmethod
    def process_prompt(params: dict[str, Any], prompt: str) -> str: ...
    @staticmethod
    def process_message(params: dict[str, Any], messages: list[dict[str, Any]]) -> Message: ...
    @staticmethod
    def process_embedding(params: dict[str, Any], text: str) -> OpenAIObject: ...
    @staticmethod
    def process_message_response(response: Optional[OpenAIObject]) -> Message: ...
    @staticmethod
    def process_prompt_response(response: Optional[OpenAIObject]) -> str: ...
