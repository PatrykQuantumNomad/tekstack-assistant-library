"""
This module provides utility functions for interacting with the OpenAI image API. 

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import base64
from io import BytesIO
from typing import Literal, Optional, Tuple

from openai import AsyncOpenAI
from PIL import Image

from ..exception.custom_exceptions import ImageGenError
from ..util.logger import AppLogger


class OpenAIImageService:
    @staticmethod
    def create_async_client(api_key: str, organization: str) -> AsyncOpenAI:
        """Creates an instance of AsyncOpenAI with the specified API key and organization.

        This method initializes an asynchronous client for interacting with the OpenAI API. It is
        designed to be used for creating a client instance that can be passed around and used
        within various parts of an application.

        Args:
            api_key (str): The API key to authenticate with the OpenAI API.
            organization (str): The organization under which the API key is registered.

        Returns:
            AsyncOpenAI: An instance of the AsyncOpenAI class initialized
                with the given credentials.
        """
        return AsyncOpenAI(api_key=api_key, organization=organization, max_retries=6)

    @staticmethod
    async def generate_image(
        client: AsyncOpenAI,
        model: str,
        prompt: str,
        size: Optional[
            Literal["256x256", "512x512", "1024x1024", "1792x1024", "1024x1792"]
        ] = "256x256",
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Generates an image using the OpenAI client.

        Args:
            client (AsyncOpenAI): The OpenAI client for making API requests.
            model (str): The name of the model to use for image generation.
            prompt (str): The prompt or text input for generating the image.
            size (Optional[str]): The size of the generated image, one of:
                "256x256", "512x512", "1024x1024", "1792x1024", "1024x1792" (default is "256x256").

        Returns:
            Tuple[str, str]: A tuple containing the revised prompt and the
                base64 encoded image in JSON format.

        Raises:
            OpenAIError: If there is an issue in thread creation due to API or network problems.
        """
        image_response = await client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            quality="standard",
            n=1,
            response_format="b64_json",
        )

        if image_response.data and len(image_response.data) == 1:
            image_data = image_response.data[0]
            return (image_data.revised_prompt, image_data.b64_json)
        else:
            raise ValueError("Image generation response is invalid.")

    @staticmethod
    def convert_b64_json_to_png(b64_json: str) -> Image.Image:
        """Converts a base64-encoced image in JSON format to a PNG image.

        Args:
            b64_json (str): The base64-encoded image data in JSON format.

        Raises:
            ImageGenError: If there are any issues with conversion.

        Returns:
            Image.Image: A Pillow Image object representing the PNG image.
        """
        try:
            # Decode the base 64 encode JSON data
            image_data = base64.b64decode(b64_json)

            # Create a BytesIO object
            image_stream = BytesIO(image_data)

            return Image.open(image_stream)
        except Exception as exc:
            AppLogger.exception("Error converting JSON to image. Error: %s", exc)
            raise ImageGenError("Error converting JSON to image.") from exc
