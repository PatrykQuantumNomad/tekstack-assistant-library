"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the embedding API.
"""

from openai_utils.service.openai_service import OpenAIService

MODEL = "text-embedding-ada-002"


def test_embedding(set_openai_key) -> None:
    """Test the embedding service."""
    params = OpenAIService.set_params(model=MODEL)

    response = OpenAIService.process_embedding(params, "Hello World!")

    assert isinstance(response, list)
    assert isinstance(response[0], dict)
    assert "index" in response[0]
    assert "embedding" in response[0]
    assert response[0]["embedding"] is not None
    assert isinstance(response[0]["embedding"][0], float)


def test_embedding_text_array(set_openai_key) -> None:
    """Test the embedding service."""
    params = OpenAIService.set_params(model=MODEL)

    response = OpenAIService.process_embedding(params, ["Hello World!", "Goodbye World!"])

    assert isinstance(response, list)
    assert len(response) == 2

    assert isinstance(response[0], dict)
    assert "index" in response[0]
    assert "embedding" in response[0]
    assert response[0]["embedding"] is not None
    assert isinstance(response[0]["embedding"][0], float)

    assert isinstance(response[1], dict)
    assert "index" in response[1]
    assert "embedding" in response[1]
    assert response[1]["embedding"] is not None
    assert isinstance(response[1]["embedding"][1], float)
