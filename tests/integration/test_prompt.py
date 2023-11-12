"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the prompt API.
"""
import pytest
from openai import AsyncOpenAI

from src.tekstack_assistant.service.openai_service import OpenAIService

MODEL = "text-davinci-003"


@pytest.mark.asyncio
async def test_get_message(openai_client: AsyncOpenAI) -> None:
    """Test the posting message to OpenAI."""

    params = OpenAIService.set_params(model=MODEL)
    response = await OpenAIService.process_prompt(
        openai_client, params=params, prompt="Hello World!"
    )

    assert response is not None
