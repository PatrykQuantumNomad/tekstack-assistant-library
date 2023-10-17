"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the prompt API.
"""
from src.tekstack_assistant.service.openai_service import OpenAIService

MODEL = "text-davinci-003"


def test_get_message(set_openai_key) -> None:
    """Test the posting message to OpenAI."""

    params = OpenAIService.set_params(model=MODEL)
    response = OpenAIService.process_prompt(params=params, prompt="Hello World!")

    assert response is not None
