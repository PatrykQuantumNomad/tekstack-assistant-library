"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the embedding API.
"""
import json
import os
from typing import List

import pytest
import tiktoken
from openai import AsyncOpenAI
from openai.types import CreateEmbeddingResponse, Embedding

from src.tekstack_assistant.job.embeddings.token_counter import RequestTokenCounter
from tekstack_assistant.service.openai_service import OpenAIService

MODEL = "text-embedding-ada-002"


@pytest.mark.asyncio
async def test_embedding(openai_client: AsyncOpenAI) -> None:
    """Test the embedding service."""
    params = OpenAIService.set_params(model=MODEL)

    embeddings: List[Embedding] = await OpenAIService.process_embedding(
        openai_client, params, "Hello World!"
    )

    assert embeddings is not None
    assert isinstance(embeddings[0], Embedding)
    embedding = embeddings[0]
    assert isinstance(embedding.embedding, list)
    assert isinstance(embedding.embedding[0], float)


@pytest.mark.asyncio
async def test_embedding_text_array(openai_client: AsyncOpenAI) -> None:
    """Test the embedding service."""
    params = OpenAIService.set_params(model=MODEL)

    embeddings: List[Embedding] = await OpenAIService.process_embedding(
        openai_client, params, ["Hello World!", "Goodbye World!"]
    )

    # output generated for other tests
    output_file = os.path.join(os.path.dirname(__file__), "data", "hello_world.json")

    # Convert each Embedding object to a Python dict
    embeddings_as_dicts = [embedding.model_dump() for embedding in embeddings]

    with open(output_file, "w", encoding="utf-8") as jsonl_outfile:
        json.dump(embeddings_as_dicts, jsonl_outfile, indent=4)

    assert embeddings is not None

    assert isinstance(embeddings[0], Embedding)
    embedding = embeddings[0]
    assert isinstance(embedding.embedding, list)
    assert isinstance(embedding.embedding[0], float)

    assert isinstance(embeddings[1], Embedding)
    embedding = embeddings[0]
    assert isinstance(embedding.embedding, list)
    assert isinstance(embedding.embedding[0], float)


@pytest.mark.asyncio
async def test_count_tokens_for_embeddings(openai_client: AsyncOpenAI) -> None:
    """Test the counting of tokens for embeddings."""

    encoding = tiktoken.get_encoding("cl100k_base")

    request_token_counter = RequestTokenCounter(encoding=encoding)

    params = OpenAIService.set_params(model=MODEL)

    prompt = "Hello World!"
    prompt_tokens = len(encoding.encode(prompt))
    response: CreateEmbeddingResponse = await OpenAIService.execute_embeddings(
        openai_client, params, prompt
    )

    assert response is not None
    assert response.usage.prompt_tokens == prompt_tokens
    assert response.usage.total_tokens == prompt_tokens

    params["input"] = prompt
    tokens = request_token_counter.count_embeddings_request_tokens(params)

    assert response.usage.total_tokens == tokens

    prompt = ["Hello World!", "Goodbye World!"]
    prompt_tokens = sum([len(encoding.encode(p)) for p in prompt])
    response: CreateEmbeddingResponse = await OpenAIService.execute_embeddings(
        openai_client, params, prompt
    )

    assert response is not None
    assert response.usage.prompt_tokens == prompt_tokens
    assert response.usage.total_tokens == prompt_tokens

    params["input"] = prompt
    tokens = request_token_counter.count_embeddings_request_tokens(params)

    assert response.usage.total_tokens == tokens
