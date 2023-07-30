"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the Utils module.
"""

import os
from importlib import reload
from typing import Any

import openai
import pytest
from openai.openai_object import OpenAIObject
from pytest_mock import MockerFixture

import src.openai_utils.service.openai_service as openai_service
from src.openai_utils.exception.custom_exceptions import (
    InvalidChatCompletionError,
    InvalidCompletionError,
)
from src.openai_utils.model.conversation import Conversation, ConversationConfig
from src.openai_utils.model.message import Message
from src.openai_utils.service.openai_service import OpenAIService


def test_set_params() -> None:
    """Testing set_params function."""

    # Define a test case
    api_key = "123"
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
        api_key=api_key,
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
    assert params["api_key"] == api_key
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


def test_process_prompt(mocker: MockerFixture):
    """Test the execution of process_prompt with openai mocked."""

    # Create a mock for 'openai.Completion.create'
    mock_create = mocker.patch("openai.Completion.create")

    # Set the mock to return a specific response
    mock_create.return_value = {"choices": [{"text": "Mocked response"}]}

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
        "api_key": "123",
    }
    prompt = "Test prompt"

    # Call the function
    response: str = OpenAIService.process_prompt(params, prompt)

    # Check that the function returned the expected result
    assert response == "Mocked response"

    # Assert the call parameters of openai.Completion.create
    mock_create.assert_called_with(
        api_key=params["api_key"],
        prompt=prompt,
        model=params["model"],
        temperature=params["temperature"],
        max_tokens=params["max_tokens"],
        top_p=params["top_p"],
        n=params["n"],
        presence_penalty=params["presence_penalty"],
        frequency_penalty=params["frequency_penalty"],
    )


def test_process_prompt_retry_behavior(mocker: MockerFixture):
    """Test the execution of process_prompt retry."""

    # Create a mock for 'openai.Completion.create'
    mock_create = mocker.patch("openai.Completion.create")

    # Setup the mock to fail twice before succeeding on the third attempt.
    mock_create.side_effect = [
        Exception("Deliberate failure."),
        Exception("Deliberate failure."),
        {"choices": [{"text": "Successful result"}]},
    ]

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")

    # Call the function, expecting it to successfully handle and recover from the exceptions
    response: str = OpenAIService.process_prompt(params, "Test prompt")

    # Assert that 'openai.Completion.create' was called three times
    assert mock_create.call_count == 3

    # Assert that process_prompt returns the expected result on the third API call
    assert response == "Successful result"


def test_process_prompt_retry_on_api_failure(mocker: MockerFixture):
    """Test process_prompt retry with error."""

    # Create a mock for 'openai.Completion.create'
    mock_create = mocker.patch("openai.Completion.create")

    # Setup the mock to simulate an API error on the first call to 'openai.Completion.create'
    # and a successful API call on the second attempt.
    mock_create.side_effect = [Exception("API Error"), {"choices": [{"text": "Hello"}]}]

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")
    prompt = "Test prompt"

    # Call the function. Given the setup of the mock, the first call will raise an API error and
    # the second call will return a successful result. If process_prompt correctly handles
    # the API error and retries the API call, this line will execute without raising an exception.
    response: str = OpenAIService.process_prompt(params, prompt)

    # Assert that 'openai.Completion.create' was called twice. This checks if process_prompt retried
    # the API call after the initial API error.
    assert mock_create.call_count == 2

    # Assert that process_prompt returns the expected result on the second API call. This checks if
    # process_prompt correctly handles the returned result of a successful API call.
    assert response == "Hello"


def test_process_prompt_retries_on_error(mocker: MockerFixture):
    """Test process_prompt retries on error."""
    # Given
    params = {
        "api_key": "test",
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
    # Create a mock for 'openai.Completion.create'
    mock_create = mocker.patch("openai.Completion.create")
    # Return API error
    mock_create.side_effect = openai.APIError("An error occurred.")

    os.environ["MAX_ATTEMPTS"] = "2"

    reload(openai_service)

    # When / Then
    with pytest.raises(openai.APIError):
        openai_service.OpenAIService.process_prompt(params, prompt)

    # Check if the function has been called 6 times (the maximum attempts)
    assert mock_create.call_count == 2


def test_process_message_use_case(mocker: MockerFixture):
    """Test process_message execution with openai mocks."""

    # Create a mock for 'openai.ChatCompletion.create'
    mock_create = mocker.patch("openai.ChatCompletion.create")

    # Mock the API response
    mock_create.return_value = {
        "choices": [{"message": {"role": "user", "content": "Orange who?"}}]
    }

    # Define the input parameters
    params = OpenAIService.set_params(model="blah")
    conversation = Conversation(
        config=ConversationConfig(app_id="blah", team="blah", channel="blah", thread_id="123"),
        history=[
            Message("system", "You are a helpful assistant."),
            Message("user", "Knock knock."),
            Message("assistant", "Who's there?"),
            Message("user", "Orange."),
        ],
    )

    # Call the function
    response: Message = OpenAIService.process_message(params, conversation.to_dict_for_open_ai())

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


def test_process_message_retry_behavior(mocker: MockerFixture):
    """Test process_message retries with openai mocks."""

    # Create a mock for 'openai.ChatCompletion.create'
    mock_create = mocker.patch("openai.ChatCompletion.create")

    # Define the side effect to raise an exception twice and return
    # a specific value on the third call
    side_effect = [
        Exception("Deliberate failure."),
        Exception("Deliberate failure."),
        {"choices": [{"message": {"role": "user", "content": "Hello"}}]},
    ]
    mock_create.side_effect = side_effect

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")

    # Call the function. Given the setup of the mock, the first
    # two calls will fail and the third call will succeed.
    # If the function correctly handles the exceptions and retries,
    # this line will execute without raising an exception.
    result: Message = OpenAIService.process_message(params, [{"role": "user", "content": "Hello"}])

    # Assert that the function executes without raising an exception
    assert result is not None


def test_process_message_retry_on_api_failure(mocker: MockerFixture):
    """Test process_message retries with errors with openai mocks."""

    # Create a mock for 'openai.ChatCompletion.create'
    mock_create = mocker.patch("openai.ChatCompletion.create")

    # Setup the mock to simulate an API error on the first call to 'openai.ChatCompletion.create'
    # and a successful API call on the second attempt.
    mock_create.side_effect = [
        Exception("API Error"),
        {"choices": [{"message": {"role": "user", "content": "Hello"}}]},
    ]

    # Define parameters for the function
    params = OpenAIService.set_params(model="blah")

    # Call the function. Given the setup of the mock, the first call will raise
    # an API error and the second call will return a successful result. If process_prompt
    # correctly handles the API error and retries the API call, this line will
    # execute without raising an exception.
    response: Message = OpenAIService.process_message(
        params, [{"role": "user", "content": "Hello"}]
    )

    # Assert that 'openai.Completion.create' was called twice. This checks if process_prompt retried
    # the API call after the initial API error.
    assert mock_create.call_count == 2

    # Assert that process_message returns the expected result on the second API call.
    # This checks if process_message correctly handles the returned result
    # of a successful API call.
    assert response.content == "Hello"


def test_process_embedding_use_case(mocker: MockerFixture):
    """Test process_embedding execution with openai mocks."""

    # Create a mock for 'openai.Embedding.create'
    mock_create = mocker.patch("openai.Embedding.create")

    # Define the return value for the mock
    mock_create.return_value = {"data": [{"embedding": [0.1, 0.2, 0.3, 0.4]}]}

    # Define the parameters and text to use in the test
    params = OpenAIService.set_params(model="blah")
    text = "Your text goes here"

    # Call the function with the test parameters and text
    response: list[dict[str, Any]] = OpenAIService.process_embedding(params, text)

    # Assert that the mock was called with the correct arguments
    mock_create.assert_called_with(model=params["model"], input=text)

    # Assert that the function returns the correct embedding
    assert response[0]["embedding"] == [0.1, 0.2, 0.3, 0.4]


def test_process_prompt_response_with_valid_response() -> None:
    """Test the process_prompt_response method with a valid response."""
    # Given
    valid_response: OpenAIObject = {"choices": [{"text": "Test choice"}]}

    # When
    result = OpenAIService.process_prompt_response(valid_response)

    # Then
    assert result == "Test choice"


def test_process_prompt_response_with_no_choices() -> None:
    """Test the process_prompt_response method with no list of choices."""
    # Given
    response_no_choices: OpenAIObject = {"choices": []}

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_no_choices)


def test_process_prompt_response_with_no_text_key():
    """Test the process_prompt_response method with no text key in the list of choices."""
    # Given
    response_no_text: OpenAIObject = {"choices": [{}]}

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_no_text)


def test_process_prompt_response_with_none():
    """Test the process_prompt_response method with a None response."""
    # Given
    response_none = None

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_none)


def test_process_prompt_response_with_no_choices_key():
    """Test the process_prompt_response method with no choices key in the response."""
    # Given
    response_no_choices_key: OpenAIObject = {"no_choices_key": "value"}

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_no_choices_key)


def test_process_prompt_response_with_invalid_choices_type():
    """Test the process_prompt_response method with an invalid choices type."""
    # Given
    response_invalid_choices_type: OpenAIObject = {"choices": "invalid type"}

    # When
    with pytest.raises(InvalidCompletionError):
        OpenAIService.process_prompt_response(response_invalid_choices_type)


# -----------------------------------------------------------------------------


def test_process_message_response_with_valid_response() -> None:
    """Test the process_message_response method with a valid response."""
    # Given
    valid_response: OpenAIObject = {
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": "Hello there, how may I assist you today?",
                },
                "finish_reason": "stop",
            }
        ]
    }

    # When
    result = OpenAIService.process_message_response(valid_response)

    # Then
    assert result.content == "Hello there, how may I assist you today?"


def test_process_message_response_with_no_choices() -> None:
    """Test the process_message_response method with no list of choices."""
    # Given
    response_no_choices: OpenAIObject = {"choices": []}

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_no_choices)


def test_process_message_response_with_no_message_key():
    """Test the process_message_response method with no message key in the list of choices."""
    # Given
    response_no_message: OpenAIObject = {"choices": [{}]}

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_no_message)


def test_process_message_response_with_none():
    """Test the process_message_response method with a None response."""
    # Given
    response_none = None

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_none)


def test_process_message_response_with_no_choices_key():
    """Test the process_message_response method with no choices key in the response."""
    # Given
    response_no_choices_key: OpenAIObject = {"no_choices_key": "value"}

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_no_choices_key)


def test_process_message_response_with_invalid_choices_type():
    """Test the process_message_response method with an invalid choices type."""
    # Given
    response_invalid_choices_type: OpenAIObject = {"choices": "invalid type"}

    # When
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_message_response(response_invalid_choices_type)


def test_process_embedding_response_none():
    """Test the process_embedding_response method with a None response."""
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_embedding_response(None)


def test_process_embedding_response_no_data():
    """Test the process_embedding_response method with no data in the response."""
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_embedding_response({})


def test_process_embedding_response_data_not_list():
    """Test the process_embedding_response method with data not a list in the response."""
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_embedding_response({"data": "not a list"})


def test_process_embedding_response_data_empty():
    """Test the process_embedding_response method with data empty in the response."""
    with pytest.raises(InvalidChatCompletionError):
        OpenAIService.process_embedding_response({"data": []})


def test_process_embedding_response_valid():
    """Test the process_embedding_response method with valid data in the response."""
    response: OpenAIObject = {"data": [{"a": 1}, {"b": 2}]}
    assert OpenAIService.process_embedding_response(response) == [{"a": 1}, {"b": 2}]


def test_process_embedding_get_bytes_single_string_input(mocker: MockerFixture):
    """Test the process_embedding_get_bytes method with a valid input."""

    # Create a mock for 'openai.Embedding.create'
    mock_create = mocker.patch("openai.Embedding.create")

    # Define the return value for the mock
    mock_create.return_value = {"data": [{"embedding": [1, 2, 3]}]}

    params = {"model": "blah"}
    text = "This is a test string."
    expected_output = b"\x00\x00\x80?\x00\x00\x00@\x00\x00@@"

    assert OpenAIService.process_embedding_get_bytes(params, text) == expected_output


def test_process_embedding_get_bytes_list_input():
    """Test the process_embedding_get_bytes method with an invalid input."""
    params = {"model": "blah"}
    text = ["This is a test string.", "This is another test string."]
    with pytest.raises(TypeError):
        OpenAIService.process_embedding_get_bytes(params, text)


def test_process_embedding_get_bytes_none_embedding(mocker: MockerFixture):
    """Test the process_embedding_get_bytes method with a invalid input."""

    # Create a mock for 'openai.Embedding.create'
    mock_create = mocker.patch("openai.Embedding.create")

    # Define the return value for the mock
    mock_create.return_value = {"data": [{"embedding": None}]}

    params = {"model": "blah"}
    text = "This string results in None embedding."

    with pytest.raises(ValueError):
        OpenAIService.process_embedding_get_bytes(params, text)


def test_process_embedding_get_bytes_non_list_embedding(mocker: MockerFixture):
    """Test the process_embedding_get_bytes method with a invalid input."""

    # Create a mock for 'openai.Embedding.create'
    mock_create = mocker.patch("openai.Embedding.create")

    # Define the return value for the mock
    mock_create.return_value = {"data": [{"embedding": "non-list embedding"}]}

    params = {"model": "blah"}
    text = "This string results in non-list embedding."

    with pytest.raises(TypeError):
        OpenAIService.process_embedding_get_bytes(params, text)
