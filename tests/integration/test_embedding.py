"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the embedding API.
"""
import json
import os

import tiktoken
from tekstack_assistant.service.openai_service import OpenAIService

from src.tekstack_assistant.job.embeddings.token_counter import RequestTokenCounter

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

    output_file = os.path.join(os.path.dirname(__file__), "data", "hello_world.json")

    with open(output_file, "w", encoding="utf-8") as jsonl_outfile:
        json.dump(response, jsonl_outfile, indent=4)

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


def test_count_tokens_for_embeddings(set_openai_key) -> None:
    """Test the counting of tokens for embeddings."""

    encoding = tiktoken.get_encoding("cl100k_base")

    request_token_counter = RequestTokenCounter(encoding=encoding)

    params = OpenAIService.set_params(model=MODEL)

    prompt = "Hello World!"
    prompt_tokens = len(encoding.encode(prompt))
    response = OpenAIService.execute_embeddings(params, prompt)

    assert response is not None
    assert response["usage"]["prompt_tokens"] == prompt_tokens
    assert response["usage"]["total_tokens"] == prompt_tokens

    params["input"] = prompt
    tokens = request_token_counter.count_embeddings_request_tokens(params)

    assert response["usage"]["total_tokens"] == tokens

    prompt = ["Hello World!", "Goodbye World!"]
    prompt_tokens = sum([len(encoding.encode(p)) for p in prompt])
    response = OpenAIService.execute_embeddings(params, prompt)

    assert response is not None
    assert response["usage"]["prompt_tokens"] == prompt_tokens
    assert response["usage"]["total_tokens"] == prompt_tokens

    params["input"] = prompt
    tokens = request_token_counter.count_embeddings_request_tokens(params)

    assert response["usage"]["total_tokens"] == tokens
