"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the messages API.
"""
from tekstack_assistant.service.openai_service import OpenAIService

MODEL = "gpt-4"


def test_get_message(set_openai_key) -> None:
    """Test the posting message to OpenAI."""

    params = OpenAIService.set_params(model=MODEL)
    response = OpenAIService.process_message(
        params=params, messages=[{"role": "user", "content": "Hello World!"}]
    )

    assert response is not None
    assert response.role == "assistant"
