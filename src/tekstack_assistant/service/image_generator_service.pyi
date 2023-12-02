from ..exception.custom_exceptions import ImageGenError as ImageGenError
from ..util.logger import AppLogger as AppLogger
from PIL import Image
from openai import AsyncOpenAI
from typing import Literal, Optional, Tuple

class OpenAIImageService:
    @staticmethod
    def create_async_client(api_key: str, organization: str) -> AsyncOpenAI: ...
    @staticmethod
    async def generate_image(client: AsyncOpenAI, model: str, prompt: str, size: Optional[Literal['256x256', '512x512', '1024x1024', '1792x1024', '1024x1792']] = ...) -> Tuple[Optional[str], Optional[str]]: ...
    @staticmethod
    def convert_b64_json_to_png(b64_json: str) -> Image.Image: ...
