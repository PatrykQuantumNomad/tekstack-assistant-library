"""
Description: Unit test for the RequestTokenCounter.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import pytest
import tiktoken
from tiktoken import Encoding

from src.tekstack_assistant.job.embeddings.token_counter import RequestTokenCounter


@pytest.fixture
def encoding() -> Encoding:
    return tiktoken.get_encoding("cl100k_base")


@pytest.fixture
def request_token_counter(encoding: Encoding) -> RequestTokenCounter:
    return RequestTokenCounter(encoding)


def test_count_embeddings_request_tokens_for_single_input(
    request_token_counter: RequestTokenCounter, encoding: Encoding
):
    """Test the count_embeddings_request_tokens method for single input completions"""
    prompt = "Once upon a time"
    prompt_tokens = len(encoding.encode(prompt))
    request_json = {"input": prompt}
    assert request_token_counter.count_embeddings_request_tokens(request_json) == prompt_tokens


def test_count_embeddings_request_tokens_for_multiple_input(
    request_token_counter: RequestTokenCounter, encoding: Encoding
):
    """Test the count_embeddings_request_tokens method for multiple inputs completions"""
    # Test multiple inputs
    prompt = ["Once upon a time", "In a galaxy far, far away"]
    prompt_tokens = sum([len(encoding.encode(p)) for p in prompt])
    request_json = {"input": prompt}
    assert request_token_counter.count_embeddings_request_tokens(request_json) == prompt_tokens
