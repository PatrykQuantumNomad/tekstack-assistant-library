from typing import Any
from unittest.mock import MagicMock

import pytest
import tiktoken
from pytest_mock import MockerFixture
from tiktoken import Encoding

from src.openai_utils.service.token_counter_service import RequestTokenCounter
from src.openai_utils.service.openai_service import OpenAIService
from src.openai_utils.model.message import Message


@pytest.fixture
def encoding() -> Encoding:
    return tiktoken.get_encoding("cl100k_base")


@pytest.fixture
def request_token_counter(encoding: Encoding) -> RequestTokenCounter:
    return RequestTokenCounter(encoding)


def test_api_endpoint_from_url(counter: RequestTokenCounter):
    """Test the API endpoint from a URL"""

    # Test a valid URL
    url = "https://api.openai.com/v1/completions"
    assert counter.api_endpoint_from_url(url) == "completions"

    # Test an invalid URL
    with pytest.raises(ValueError):
        counter.api_endpoint_from_url("https://invalid-url.com")


def test_count_tokens_in_request_for_completions_endpoint(
    request_token_counter: RequestTokenCounter, mocker: MockerFixture
):
    """Test the count_tokens_in_request method for completions"""

    # Arrange
    request_json: dict[str, Any] = OpenAIService.set_params(model="test_model")
    request_url = "https://api.openai.com/v1/completions"

    # Act / Assert
    with pytest.raises(NotImplementedError, match=r'API endpoint "completions" not supported yet.'):
        request_token_counter.count_tokens_in_request(request_json, request_url)


def test_count_tokens_in_request_for_chat_completions_endpoint(
    request_token_counter: RequestTokenCounter, mocker: MockerFixture
):
    """Test the count_tokens_in_request method for chat completions"""

    # Arrange
    request_json: dict[str, Any] = OpenAIService.set_params(model="test_model")
    request_url = "https://api.openai.com/v1/chat/completions"

    # Act / Assert
    with pytest.raises(
        NotImplementedError, match=r'API endpoint "chat/completions" not supported yet.'
    ):
        request_token_counter.count_tokens_in_request(request_json, request_url)


def test_count_tokens_in_request_for_embeddings_endpoint(
    request_token_counter: RequestTokenCounter, mocker: MockerFixture
):
    """Test the count_tokens_in_request method for embeddings"""

    # Arrange
    request_json: dict[str, Any] = OpenAIService.set_params(model="test_model")
    request_url = "https://api.openai.com/v1/embeddings"

    # Create a mock for count_embeddings_request_tokens method
    mock_embedding_request_tokens = mocker.patch.object(
        request_token_counter, "count_embeddings_request_tokens", return_value=100
    )

    request_token_counter.count_tokens_in_request(request_json, request_url)

    mock_embedding_request_tokens.assert_called_once_with(request_json)


def test_count_tokens_in_request_for_unsupported_endpoint_raises_error(
    request_token_counter: RequestTokenCounter,
):
    """Test the count_tokens_in_request method for unsupported endpoints"""

    # Arrange
    request_json: dict[str, Any] = OpenAIService.set_params(model="test_model")
    request_url = "https://api.openai.com/v1/unsupported"

    # Act / Assert
    with pytest.raises(NotImplementedError, match=r'API endpoint "unsupported" not supported yet.'):
        request_token_counter.count_tokens_in_request(request_json, request_url)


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
