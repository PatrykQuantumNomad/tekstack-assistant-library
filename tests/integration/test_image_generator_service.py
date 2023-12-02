"""
Integration test for the Image generator OpenAI API.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import os
from typing import Tuple

import pytest
from openai import AsyncOpenAI

from src.tekstack_assistant.service.image_generator_service import OpenAIImageService

MODEL = "dall-e-3"


@pytest.mark.asyncio
async def test_generating_image(openai_client: AsyncOpenAI):
    image_response = await OpenAIImageService.generate_image(
        openai_client, MODEL, "Terminator happy emoji", "1024x1024"
    )

    assert image_response is not None
    assert isinstance(image_response, Tuple)
    assert image_response[1] is not None

    image = OpenAIImageService.convert_b64_json_to_png(image_response[1])

    assert image is not None

    image.show()
