"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the Utils module.
"""

import os
from importlib import reload
from typing import Any, List, Tuple
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest
from httpx import URL
from openai import APIConnectionError, APIError, AsyncOpenAI
from openai.types import Completion, CompletionChoice, Embedding
from openai.types.chat.chat_completion import ChatCompletion, Choice
from openai.types.chat.chat_completion_message import ChatCompletionMessage
from openai.types.create_embedding_response import CreateEmbeddingResponse, Usage
from pytest_mock import MockerFixture

import src.tekstack_assistant.service.openai_service as openai_service
from src.tekstack_assistant.exception.custom_exceptions import (
    InvalidChatCompletionError,
    InvalidCompletionError,
    InvalidEmbeddingError,
)
from src.tekstack_assistant.model.conversation import Conversation, ConversationConfig
from src.tekstack_assistant.model.message import Message
from src.tekstack_assistant.service.openai_service import OpenAIService


@pytest.fixture
def mock_openai_client_completions(mocker: MockerFixture) -> Tuple[MagicMock, AsyncMock]:
    """Fixture to create client mocks for completions API.return_value"""
    # Create a mock client with the spec of your AsyncOpenAI class
    mock_client = MagicMock(spec=AsyncOpenAI)

    # Manually set up the 'completions' attribute with a mock
    mock_completions = MagicMock()
    mock_client.configure_mock(completions=mock_completions)

    # Mock the 'create' method of the 'completions' attribute
    mock_create = mocker.patch.object(
        mock_completions, "create", new_callable=AsyncMock, spec_set=True
    )

    return mock_client, mock_create


@pytest.fixture
def mock_openai_client_chat_completions(mocker: MockerFixture) -> Tuple[MagicMock, AsyncMock]:
    """Fixture to create client mocks for completions API.return_value"""
    # Create a mock client with the spec of your AsyncOpenAI class
    mock_client = MagicMock(spec=AsyncOpenAI)

    # Manually set up the 'chat.completions' attribute with a mock
    mock_completions = MagicMock()
    mock_chat = MagicMock()
    mock_chat.configure_mock(completions=mock_completions)
    mock_client.configure_mock(chat=mock_chat)

    # Mock the 'create' method of the 'completions' attribute
    mock_create = mocker.patch.object(
        mock_completions, "create", new_callable=AsyncMock, spec_set=True
    )

    return mock_client, mock_create


def test_set_params() -> None:
    """Testing set_params function."""

    # Define a test case
    model = "blah"
    suffix = "AI"
    max_tokens = 100
    temperature = 0.8
    top_p = 1.0
    n = 1
    stream = True
    logprobs = 1
    echo = True
    stop = "STOPNOW"
    presence_penalty = 0.2
    frequency_penalty = 0.3
    best_of = 2
    logit_bias = {"50256": -100}

    # Call the function with the test case
    params: dict[str, Any] = OpenAIService.set_params(
        model=model,
        suffix=suffix,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=top_p,
        n=n,
        presence_penalty=presence_penalty,
        frequency_penalty=frequency_penalty,
        stream=stream,
        logprobs=logprobs,
        echo=echo,
        stop=stop,
        best_of=best_of,
        logit_bias=logit_bias,
    )

    # Assert the function returns the expected result
    assert params["model"] == model
    assert params["suffix"] == suffix
    assert params["max_tokens"] == max_tokens
    assert params["temperature"] == temperature
    assert params["top_p"] == top_p
    assert params["n"] == n
    assert params["stream"] == stream
    assert params["logprobs"] == logprobs
    assert params["echo"] == echo
    assert params["stop"] == stop
    assert params["presence_penalty"] == presence_penalty
    assert params["frequency_penalty"] == frequency_penalty
    assert params["best_of"] == best_of
    assert params["logit_bias"] == logit_bias


@pytest.mark.asyncio
async def test_process_prompt(mock_openai_client_completions: Tuple[MagicMock, AsyncMock]):
    """Test the execution of process_prompt with openai mocked."""

    # Create mocks
    mock_client, mock_create = mock_openai_client_completions

    # Set the mock to return a specific response
    mock_create.return_value = Completion(
        id="test",
        created=1589478378,
        model="test",
        object="text_completion",
        choices=[
            CompletionChoice(text="Mocked response", finish_reason="stop", logprobs=None, index=0)
        ],
    )

    # Define the input parameters
    params = {
        "model": "test-model",
        "suffix": None,
        "max_tokens": 10,
        "temperature": 0.7,
        "top_p": 1,
        "n": 1,
        "presence_penalty": 0,
        "frequency_penalty": 0,
    }
    prompt = "Test prompt"

    # Call the function
    response: str = await OpenAIService.process_prompt(mock_client, params, prompt)

    # Check that the function returned the expected result
    assert response == "Mocked response"

    # Assert the call parameters of openai.Completion.create
    mock_create.assert_called_with(
        prompt=prompt,
        model=params["model"],
        temperature=params["temperature"],
        max_tokens=params["max_tokens"],
        top_p=params["top_p"],
        n=params["n"],
        presence_penalty=params["presence_penalty"],
        frequency_penalty=params["frequency_penalty"],
    )


@pytest.mark.asyncio
async def test_process_prompt_retry_behavior(
    mock_openai_client_completions: Tuple[MagicMock, AsyncMock]
):
    """Test the execution of process_prompt retry."""

    # Create mocks
    mock_client, mock_create = mock_openai_client_completions

    # Setup the mock to fail twice before succeeding on the third attempt.
    mock_create.side_effect = [
        APIConnectionError(
            message="An error occurred.",
            request=httpx.Request(method="GET", url=URL("testing.com")),
        ),
        APIConnectionError(
            message="An error occurred.",
            request=httpx.Request(method="GET", url=URL("testing.com")),
        ),
        Completion(
            id="test",
            created=1589478378,
            model="test",
            object="text_completion",
            choices=[
                CompletionChoice(
                    text="Successful result", finish_reason="stop", logprobs=None, index=0
                )
            ],
        ),
    ]

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")

    # Call the function, expecting it to successfully handle and recover from the exceptions
    response: str = await OpenAIService.process_prompt(mock_client, params, "Test prompt")

    # Assert that completions was called three times
    assert mock_create.call_count == 3

    # Assert that process_prompt returns the expected result on the third API call
    assert response == "Successful result"


@pytest.mark.asyncio
async def test_process_prompt_retry_on_api_failure(
    mock_openai_client_completions: Tuple[MagicMock, AsyncMock]
):
    """Test process_prompt retry with error."""

    # Create mocks
    mock_client, mock_create = mock_openai_client_completions

    # Setup the mock to simulate an API error on the first call to 'openai.Completion.create'
    # and a successful API call on the second attempt.
    mock_create.side_effect = [
        APIError(
            message="An error occurred.",
            request=httpx.Request(method="GET", url=URL("testing.com")),
            body=None,
        ),
        Completion(
            id="test",
            created=1589478378,
            model="test",
            object="text_completion",
            choices=[CompletionChoice(text="Hello", finish_reason="stop", logprobs=None, index=0)],
        ),
    ]

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")
    prompt = "Test prompt"

    # Call the function. Given the setup of the mock, the first call will raise an API error and
    # the second call will return a successful result. If process_prompt correctly handles
    # the API error and retries the API call, this line will execute without raising an exception.
    response: str = await OpenAIService.process_prompt(mock_client, params, prompt)

    # Assert that 'openai.Completion.create' was called twice. This checks if process_prompt retried
    # the API call after the initial API error.
    assert mock_create.call_count == 2

    # Assert that process_prompt returns the expected result on the second API call. This checks if
    # process_prompt correctly handles the returned result of a successful API call.
    assert response == "Hello"


@pytest.mark.asyncio
async def test_process_prompt_retries_on_error(
    mock_openai_client_completions: Tuple[MagicMock, AsyncMock]
):
    """Test process_prompt retries on error."""
    # Given
    params = {
        "model": "test",
        "suffix": "test",
        "max_tokens": 5,
        "temperature": 1,
        "top_p": 1,
        "n": 1,
        "frequency_penalty": 1,
        "presence_penalty": 1,
    }
    prompt = "test prompt"

    # Create mocks
    mock_client, mock_create = mock_openai_client_completions

    # Return API error
    mock_create.side_effect = APIConnectionError(
        message="An error occurred.", request=httpx.Request(method="GET", url=URL("testing.com"))
    )

    os.environ["MAX_ATTEMPTS"] = "2"

    reload(openai_service)

    # When / Then
    with pytest.raises(APIConnectionError):
        await openai_service.OpenAIService.process_prompt(mock_client, params, prompt)

    # Check if the function has been called 2 times (the maximum attempts)
    assert mock_create.call_count == 2


@pytest.mark.asyncio
async def test_process_message_use_case(
    mock_openai_client_chat_completions: Tuple[MagicMock, AsyncMock]
):
    """Test process_message execution with openai mocks."""

    # Create mocks
    mock_client, mock_create = mock_openai_client_chat_completions

    # Mock the API response
    mock_create.return_value = ChatCompletion(
        id="test_id",
        created=1589478378,
        model="test",
        object="chat.completion",
        choices=[
            Choice(
                finish_reason="stop",
                index=0,
                message=ChatCompletionMessage(content="Orange who?", role="assistant"),
            )
        ],
    )

    # Define the input parameters
    params = OpenAIService.set_params(model="blah")
    conversation = Conversation(
        config=ConversationConfig(team="blah", channel="blah", thread_id="123"),
        history=[
            Message("system", "You are a helpful assistant."),
            Message("user", "Knock knock."),
            Message("assistant", "Who's there?"),
            Message("user", "Orange."),
        ],
    )

    # Call the function
    response: Message = await OpenAIService.process_message(
        mock_client, params, conversation.to_dict_for_open_ai()
    )

    # Check that the function returned the expected result
    assert response.content == "Orange who?"

    # Assert the call parameters of openai.ChatCompletion.create
    mock_create.assert_called_with(
        model=params["model"],
        messages=conversation.to_dict_for_open_ai(),
        temperature=params["temperature"],
        top_p=params["top_p"],
        n=1,
        stream=False,
        max_tokens=params["max_tokens"],
        frequency_penalty=params["frequency_penalty"],
        presence_penalty=params["presence_penalty"],
    )


@pytest.mark.asyncio
async def test_process_message_retry_on_api_failure(
    mock_openai_client_chat_completions: Tuple[MagicMock, AsyncMock]
):
    """Test process_message retries with errors with openai mocks."""

    # Create mocks
    mock_client, mock_create = mock_openai_client_chat_completions

    # and a successful API call on the second attempt.
    mock_create.side_effect = [
        APIError(
            message="An error occurred.",
            request=httpx.Request(method="GET", url=URL("testing.com")),
            body=None,
        ),
        ChatCompletion(
            id="test_id",
            created=1589478378,
            model="test",
            object="chat.completion",
            choices=[
                Choice(
                    finish_reason="stop",
                    index=0,
                    message=ChatCompletionMessage(content="Hello", role="assistant"),
                )
            ],
        ),
    ]

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")

    # Call the function. Given the setup of the mock, the first call will raise
    # an API error and the second call will return a successful result. If process_prompt
    # correctly handles the API error and retries the API call, this line will
    # execute without raising an exception.
    response: Message = await OpenAIService.process_message(
        mock_client, params, [{"role": "user", "content": "Hello"}]
    )

    # Assert that 'openai.Completion.create' was called twice. This checks if process_prompt retried
    # the API call after the initial API error.
    assert mock_create.call_count == 2

    # Assert that process_message returns the expected result on the second API call.
    # This checks if process_message correctly handles the returned result
    # of a successful API call.
    assert response.content == "Hello"


@pytest.mark.asyncio
async def test_process_embedding_use_case(mocker: MockerFixture):
    """Test process_embedding execution with openai mocks."""

    # Create a mock client with the spec of your AsyncOpenAI class
    mock_client = MagicMock(spec=AsyncOpenAI)

    # Manually set up the 'embeddings' attribute with a mock
    mock_embeddings = MagicMock()
    mock_client.configure_mock(embeddings=mock_embeddings)

    # Mock the 'create' method of the 'embeddings' attribute
    mock_create = mocker.patch.object(
        mock_embeddings, "create", new_callable=AsyncMock, spec_set=True
    )

    # Define the return value for the mock
    mock_create.return_value = CreateEmbeddingResponse(
        data=[Embedding(object="embedding", index=0, embedding=[0.1, 0.2, 0.3, 0.4])],
        object="list",
        model="test",
        usage=Usage(prompt_tokens=10, total_tokens=30),
    )

    # Define the parameters and text to use in the test
    params = OpenAIService.set_params(model="blah")
    text = "Your text goes here"

    # Call the function with the test parameters and text
    embeddings: List[Embedding] = await OpenAIService.process_embedding(mock_client, params, text)

    # Assert that the mock was called with the correct arguments
    mock_create.assert_called_with(model=params["model"], input=text, encoding_format="float")

    # Assert that the function returns the correct embedding
    assert embeddings[0].embedding == [0.1, 0.2, 0.3, 0.4]


def test_process_prompt_response_with_valid_response() -> None:
    """Test the process_prompt_response method with a valid response."""
    # Given
    valid_response = Completion(
        id="test",
        created=1589478378,
        model="test",
        object="text_completion",
        choices=[
            CompletionChoice(text="Test choice", finish_reason="stop", logprobs=None, index=0)
        ],
    )
    # When
    result = OpenAIService.process_prompt_response(valid_response)

    # Then
    assert result == "Test choice"


def test_process_prompt_response_with_no_choices() -> None:
    """Test the process_prompt_response method with no list of choices."""
    # Given
    response_no_choices = Completion(
        id="test",
        created=1589478378,
        model="test",
        object="text_completion",
        choices=[],
    )

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_no_choices)


def test_process_prompt_response_with_none():
    """Test the process_prompt_response method with a None response."""
    # Given
    response_none = None

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_none)


def test_process_message_response_with_valid_response() -> None:
    """Test the process_message_response method with a valid response."""
    # Given
    valid_response = ChatCompletion(
        id="test_id",
        created=1589478378,
        model="test",
        object="chat.completion",
        choices=[
            Choice(
                finish_reason="stop",
                index=0,
                message=ChatCompletionMessage(
                    content="Hello there, how may I assist you today?", role="assistant"
                ),
            )
        ],
    )
    # When
    result = OpenAIService.process_message_response(valid_response)

    # Then
    assert result.content == "Hello there, how may I assist you today?"


def test_process_message_response_with_no_choices() -> None:
    """Test the process_message_response method with no list of choices."""
    # Given
    response_no_choices = ChatCompletion(
        id="test_id",
        created=1589478378,
        model="test",
        object="chat.completion",
        choices=[],
    )

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_no_choices)


def test_process_message_response_with_none():
    """Test the process_message_response method with a None response."""
    # Given
    response_none = None

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_none)


def test_process_embedding_response_none():
    """Test the process_embedding_response method with a None response."""
    with pytest.raises(InvalidEmbeddingError):
        OpenAIService.process_embedding_response(None)


def test_process_embedding_response_data_empty():
    """Test the process_embedding_response method with data empty in the response."""
    with pytest.raises(InvalidEmbeddingError):
        OpenAIService.process_embedding_response(
            CreateEmbeddingResponse(
                data=[],
                object="list",
                model="test",
                usage=Usage(prompt_tokens=10, total_tokens=30),
            )
        )


def test_process_embedding_response_valid():
    """Test the process_embedding_response method with valid data in the response."""
    response = CreateEmbeddingResponse(
        data=[Embedding(object="embedding", index=0, embedding=[0.1, 0.2, 0.3, 0.4])],
        object="list",
        model="test",
        usage=Usage(prompt_tokens=10, total_tokens=30),
    )

    assert OpenAIService.process_embedding_response(response) == [
        Embedding(object="embedding", index=0, embedding=[0.1, 0.2, 0.3, 0.4])
    ]


@pytest.mark.asyncio
async def test_process_embedding_get_bytes_single_string_input(mocker: MockerFixture):
    """Test the process_embedding_get_bytes method with a valid input."""

    # Create a mock client with the spec of your AsyncOpenAI class
    mock_client = MagicMock(spec=AsyncOpenAI)

    # Manually set up the 'embeddings' attribute with a mock
    mock_embeddings = MagicMock()
    mock_client.configure_mock(embeddings=mock_embeddings)

    # Mock the 'create' method of the 'embeddings' attribute
    mock_create = mocker.patch.object(
        mock_embeddings, "create", new_callable=AsyncMock, spec_set=True
    )

    # Define the return value for the mock
    mock_create.return_value = CreateEmbeddingResponse(
        data=[Embedding(object="embedding", index=0, embedding=[1, 2, 3])],
        object="list",
        model="test",
        usage=Usage(prompt_tokens=10, total_tokens=30),
    )

    params = {"model": "blah"}
    text = "This is a test string."
    expected_output = b"\x00\x00\x80?\x00\x00\x00@\x00\x00@@"

    assert (
        await OpenAIService.process_embedding_get_bytes(mock_client, params, text)
        == expected_output
    )


@pytest.mark.asyncio
async def test_process_embedding_get_bytes_list_input():
    """Test the process_embedding_get_bytes method with an invalid input."""
    params = {"model": "blah"}
    text = ["This is a test string.", "This is another test string."]
    with pytest.raises(TypeError):
        await OpenAIService.process_embedding_get_bytes(MagicMock(spec=AsyncOpenAI), params, text)


@pytest.mark.asyncio
async def test_process_embedding_get_bytes_none_embedding(mocker: MockerFixture):
    """Test the process_embedding_get_bytes method with a invalid input."""

    # Create a mock client with the spec of your AsyncOpenAI class
    mock_client = MagicMock(spec=AsyncOpenAI)

    # Manually set up the 'embeddings' attribute with a mock
    mock_embeddings = MagicMock()
    mock_client.configure_mock(embeddings=mock_embeddings)

    # Mock the 'create' method of the 'embeddings' attribute
    mock_create = mocker.patch.object(
        mock_embeddings, "create", new_callable=AsyncMock, spec_set=True
    )

    # Define the return value for the mock
    mock_create.return_value = CreateEmbeddingResponse(
        data=[],
        object="list",
        model="test",
        usage=Usage(prompt_tokens=10, total_tokens=30),
    )

    params = {"model": "blah"}
    text = "This string results in None embedding."

    with pytest.raises(InvalidEmbeddingError):
        await OpenAIService.process_embedding_get_bytes(mock_client, params, text)
