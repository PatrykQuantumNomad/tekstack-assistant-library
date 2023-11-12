"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the messages API.
"""
import pytest
from openai import AsyncOpenAI

from tekstack_assistant.service.openai_service import OpenAIService

MODEL = "gpt-4"


@pytest.mark.asyncio
async def test_get_message(openai_client: AsyncOpenAI) -> None:
    """Test the posting message to OpenAI."""

    params = OpenAIService.set_params(model=MODEL)
    response = await OpenAIService.process_message(
        openai_client, params=params, messages=[{"role": "user", "content": "Hello World!"}]
    )

    assert response is not None
    assert response.role == "assistant"
