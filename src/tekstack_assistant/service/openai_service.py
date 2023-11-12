"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: This module provides utility functions to interact with the OpenAI API.
It provides functions to set parameters for the OpenAI model, process prompts,
process messages, and create embeddings.
"""
from typing import Any, List, Optional, Union

import numpy as np
from openai import AsyncOpenAI
from openai.types import Completion, CompletionChoice, CreateEmbeddingResponse, Embedding
from openai.types.chat.chat_completion import ChatCompletion, Choice
from openai.types.chat.chat_completion_message import ChatCompletionMessage

from ..exception.custom_exceptions import (
    InvalidChatCompletionError,
    InvalidCompletionError,
    InvalidEmbeddingError,
)
from ..model.message import Message
from ..util.connection import retry_configurable
from ..util.logger import AppLogger


class OpenAIService:
    """This service class provides utility functions for OpenAI API interactions."""

    @staticmethod
    def set_params(
        model: str,
        suffix: Optional[str] = None,
        max_tokens: int = 256,
        temperature: float = 0.7,
        top_p: float = 1,
        n: int = 1,
        stream: Optional[bool] = False,
        logprobs: Optional[int] = None,
        echo: Optional[bool] = False,
        stop: Optional[str] = None,
        presence_penalty: Optional[float] = 0,
        frequency_penalty: Optional[float] = 0,
        best_of: Optional[int] = 1,
        logit_bias: Optional[dict[str, int]] = None,
    ) -> dict[str, Any]:
        """Set parameters for OpenAI's model.

        Args:
            The arguments to this function are the parameters for the OpenAI API, which are
            explained in detail in the OpenAI API reference documentation.

        Returns:
            dict: A dictionary of the parameters for the OpenAI model.
        """

        AppLogger.debug(
            (
                "Params:\n"
                "Model: %s\n"
                "Suffix: %s\n"
                "Max Tokens: %s\n"
                "Temperature: %s\n"
                "Top-P: %s\n"
                "N: %s\n"
                "Stream: %s\n"
                "LogProbs: %s\n"
                "Echo: %s\n"
                "Stop: %s\n"
                "Presence Penalty: %s\n"
                "Frequency Penalty: %s\n"
                "Best Of: %s\n"
                "Logit Bias: %s\n"
            ),
            model,
            suffix,
            max_tokens,
            temperature,
            top_p,
            n,
            stream,
            logprobs,
            echo,
            stop,
            presence_penalty,
            frequency_penalty,
            best_of,
            logit_bias,
        )

        params: dict[str, Any] = {}

        params["model"] = model
        params["suffix"] = suffix
        params["max_tokens"] = max_tokens
        params["temperature"] = temperature
        params["top_p"] = top_p
        params["n"] = n
        params["stream"] = stream
        params["logprobs"] = logprobs
        params["echo"] = echo
        params["stop"] = stop
        params["presence_penalty"] = presence_penalty
        params["frequency_penalty"] = frequency_penalty
        params["best_of"] = best_of
        params["logit_bias"] = logit_bias

        return params

    @staticmethod
    def create_async_client(api_key: str, organization: str) -> AsyncOpenAI:
        """Creates an instance of AsyncOpenAI with the specified API key and organization.

        This method initializes an asynchronous client for interacting with the OpenAI API. It is
        designed to be used for creating a client instance that can be passed around and used
        within various parts of an application.

        Args:
            api_key (str): The API key to authenticate with the OpenAI API.
            organization (str): The organization under which the API key is registered.

        Returns:
            AsyncOpenAI: An instance of the AsyncOpenAI class initialized
                with the given credentials.
        """
        return AsyncOpenAI(api_key=api_key, organization=organization)

    @staticmethod
    async def process_prompt(client: AsyncOpenAI, params: dict[str, Any], prompt: str) -> str:
        """Retrieve a text completion from the OpenAI API.
        Only one completion choices to generate for the prompt.

        Args:
            client (AsyncOpenAI): OpenAI async client
            params (dict): Parameters for the OpenAI API.
            prompt (str): The initial text to which the AI will respond.

        Returns:
            str: A text completion from the OpenAI API.
        """

        # One chat completion choices to generate for each input message.
        params["n"] = 1
        response: Completion = await OpenAIService.execute_completion(client, params, prompt)

        return OpenAIService.process_prompt_response(response)

    @staticmethod
    @retry_configurable()
    async def execute_completion(
        client: AsyncOpenAI, params: dict[str, Any], prompt: Union[str, list[str]]
    ) -> Completion:
        """Retrieve a text completion from the OpenAI API.

        Args:
            client (AsyncOpenAI): OpenAI async client
            params (dict): Parameters for the OpenAI API.
            prompt (Union[str, list[str]]): The initial text to which the AI will respond.

        Returns:
            Completion: An Completion representing the response from the OpenAI API.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
        """

        # Build dictionary of parameters
        param_dict = {
            "prompt": prompt,
            "model": params.get("model"),
            "suffix": params.get("suffix"),
            "max_tokens": params.get("max_tokens"),
            "temperature": params.get("temperature"),
            "top_p": params.get("top_p"),
            "n": params.get("n"),
            "stream": params.get("stream"),
            "logprobs": params.get("logprobs"),
            "echo": params.get("echo"),
            "stop": params.get("stop"),
            "presence_penalty": params.get("presence_penalty"),
            "frequency_penalty": params.get("frequency_penalty"),
            "best_of": params.get("best_of"),
            "logit_bias": params.get("logit_bias"),
        }

        # Remove None values from dictionary
        param_dict = {k: v for k, v in param_dict.items() if v is not None}

        # Call function with dictionary of parameters
        response: Completion = await client.completions.create(**param_dict)  # type: ignore

        AppLogger.debug("Prompt response: %s", response)

        return response

    @staticmethod
    async def process_message(
        client: AsyncOpenAI,
        params: dict[str, Any],
        messages: list[dict[str, Any]],
    ) -> Message:
        """Process a list of messages using the OpenAI API.
        Only one chat completion choices to generate for the messages.

        Args:
            client (AsyncOpenAI): OpenAI async client
            params (dict): Parameters for the OpenAI API.
            messages (list): A list of dictionaries representing messages.

        Returns:
            Message: An OpenAI API message response.
        """

        # One chat completion choices to generate for each input message.
        params["n"] = 1

        response: ChatCompletion = await OpenAIService.execute_chat_completion(
            client, params, messages
        )

        return OpenAIService.process_message_response(response)

    @staticmethod
    @retry_configurable()
    async def execute_chat_completion(
        client: AsyncOpenAI,
        params: dict[str, Any],
        messages: list[dict[str, Any]],
    ) -> ChatCompletion:
        """Process a list of messages using the OpenAI API.

        Args:
            client (AsyncOpenAI): OpenAI async client
            params (dict): Parameters for the OpenAI API.
            messages (list): A list of dictionaries representing messages.

        Returns:
            ChatCompletion: An ChatCompletion representing the response from the OpenAI API.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
        """
        # Build dictionary of parameters
        param_dict = {
            "model": params.get("model"),
            "messages": messages,
            "temperature": params.get("temperature"),
            "top_p": params.get("top_p"),
            "n": params.get("n"),
            "stream": params.get("stream"),
            "stop": params.get("stop"),
            "max_tokens": params.get("max_tokens"),
            "presence_penalty": params.get("presence_penalty"),
            "frequency_penalty": params.get("frequency_penalty"),
            "logit_bias": params.get("logit_bias"),
        }

        # Remove None values from dictionary
        param_dict = {k: v for k, v in param_dict.items() if v is not None}

        # Call function with dictionary of parameters
        response: ChatCompletion = await client.chat.completions.create(**param_dict)

        AppLogger.debug("Message response: %s", response)

        return response

    @staticmethod
    async def process_embedding(
        client: AsyncOpenAI,
        params: dict[str, Any],
        text: Union[str, list[str]],
    ) -> List[Embedding]:
        """Create an embedding for the given text using the specified OpenAI model.

        Args:
            client (AsyncOpenAI): OpenAI async client
            params (dict): Parameters for the OpenAI API.
            text (Union[str, list[str]]): The input text for which an embedding should be created.

        Returns:
            List[Embedding]: An OpenAI API embeddings
        """

        response: CreateEmbeddingResponse = await OpenAIService.execute_embeddings(
            client, params, text
        )

        return OpenAIService.process_embedding_response(response)

    @staticmethod
    @retry_configurable()
    async def execute_embeddings(
        client: AsyncOpenAI, params: dict[str, Any], text: Union[str, list[str]]
    ) -> CreateEmbeddingResponse:
        """Create an embedding for the given text using the specified OpenAI model.

        Args:
            client (AsyncOpenAI): OpenAI async client
            embedding (Embedding): The 'openai' module imported from the OpenAI package.
            params (dict): Parameters for the OpenAI API.
            text (Union[str, list[str]]): The input text for which an embedding should be created.

        Returns:
            CreateEmbeddingResponse: An CreateEmbeddingResponse representing the response from the OpenAI API.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
        """
        # Build dictionary of parameters
        param_dict = {"model": params.get("model"), "input": text, "encoding_format": "float"}

        # Remove None values from dictionary
        param_dict = {k: v for k, v in param_dict.items() if v is not None}

        response = await client.embeddings.create(**param_dict)  # type: ignore

        AppLogger.debug("Embedding response: %s", response)

        return response

    @staticmethod
    def process_embedding_response(response: Optional[CreateEmbeddingResponse]) -> List[Embedding]:
        """Process the response from OpenAI API and retrieve the content"""

        if response is not None:
            data: List[Embedding] = response.data
            if len(data) > 0:
                return data

        raise InvalidEmbeddingError("Invalid response from OpenAI API")

    @staticmethod
    def process_message_response(response: Optional[ChatCompletion]) -> Message:
        """Process the response from OpenAI API and retrieve the content
        from the first choice if it exists.

        Args:
            response (Optional[ChatCompletion]): The response from OpenAI API.

        Returns:
            str: The content from the first choice if it exists, else None.

        Raises:
            InvalidChatCompletionError: Raised when the response is invalid.
        """
        if response is not None:
            choices: List[Choice] = response.choices

            if len(choices) > 0:
                choice: Choice = choices[0]
                message: ChatCompletionMessage = choice.message

                if message.content is None:
                    raise InvalidChatCompletionError("No content.")

                return Message(message.role, message.content)

        raise InvalidChatCompletionError("Invalid response from OpenAI API")

    @staticmethod
    def process_prompt_response(response: Optional[Completion]) -> str:
        """Process the response from OpenAI API and retrieve the text
        from the first choice if it exists.

        Args:
            response (Optional[Completion]): The response from OpenAI API, which
            is a dictionary that contains a key 'choices' with a list of
            dictionaries as its value. Each dictionary in the list
            contains a key 'text'.

        Returns:
            str: The text from the first choice if it exists, else None.

        Raises:
            InvalidCompletionError: Raised when the response is invalid.
        """

        if response is not None:
            choices = response.choices
            if len(choices) > 0:
                choice: CompletionChoice = choices[0]  # Only take the first choice
                return choice.text

        raise InvalidCompletionError("Invalid response from OpenAI API")

    @staticmethod
    async def process_embedding_get_bytes(
        client: AsyncOpenAI, params: dict[str, Any], text: str
    ) -> bytes:
        """Create an embedding for the given text using the specified OpenAI model.

        Args:
            client (AsyncOpenAI): OpenAI async client
            params (dict): Parameters for the OpenAI API.
            text (str): The input text for which an embedding should be created.
        Returns:
            bytes: The embedding converted to bytes.
        """
        if isinstance(text, list):
            raise TypeError(
                "The 'text' parameter should be a single string, not a list of strings."
            )

        embeddings: List[Embedding] = await OpenAIService.process_embedding(client, params, text)

        if len(embeddings) == 0:
            raise InvalidEmbeddingError("No embeddings returned.")

        embedding = embeddings[0].embedding
        result = np.array(embedding, dtype=np.float32)
        return result.tobytes()
