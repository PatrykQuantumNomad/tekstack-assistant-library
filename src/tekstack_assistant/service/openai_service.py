"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: This module provides utility functions to interact with the OpenAI API.
It provides functions to set parameters for the OpenAI model, process prompts,
process messages, and create embeddings.
"""
from typing import Any, Optional, Union

import numpy as np
import openai
from openai.openai_object import OpenAIObject

from ..exception.custom_exceptions import InvalidChatCompletionError, InvalidCompletionError
from ..model.message import Message
from ..util.connection import retry_configurable
from ..util.logger import AppLogger


class OpenAIService:
    """This service class provides utility functions for OpenAI API interactions."""

    @staticmethod
    def set_params(
        model: str,
        api_key: Optional[str] = None,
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
                "Presence Penalty %s\n"
                "Frequency Penalty: %s\n"
                "Best Of: %s\n"
                "Logit Bias: %s"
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

        params["api_key"] = api_key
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
    def process_prompt(params: dict[str, Any], prompt: str) -> str:
        """Retrieve a text completion from the OpenAI API.
        Only one completion choices to generate for the prompt.

        Args:
            params (dict): Parameters for the OpenAI API.
            prompt (str): The initial text to which the AI will respond.

        Returns:
            str: A text completion from the OpenAI API.
        """

        # One chat completion choices to generate for each input message.
        params["n"] = 1
        response: OpenAIObject = OpenAIService.execute_completion(params, prompt)

        return OpenAIService.process_prompt_response(response)

    @staticmethod
    @retry_configurable()
    def execute_completion(params: dict[str, Any], prompt: Union[str, list[str]]) -> OpenAIObject:
        """Retrieve a text completion from the OpenAI API.

        Args:
            params (dict): Parameters for the OpenAI API.
            prompt (Union[str, list[str]]): The initial text to which the AI will respond.

        Returns:
            OpenAIObject: An OpenAIObject representing the response from the OpenAI API.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
        """

        # Build dictionary of parameters
        param_dict = {
            "api_key": params.get("api_key"),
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
        response: OpenAIObject = openai.Completion.create(**param_dict)  # type: ignore

        AppLogger.debug("Prompt response: %s", response)

        return response

    @staticmethod
    def process_message(
        params: dict[str, Any],
        messages: list[dict[str, Any]],
    ) -> Message:
        """Process a list of messages using the OpenAI API.
        Only one chat completion choices to generate for the messages.

        Args:
            params (dict): Parameters for the OpenAI API.
            messages (list): A list of dictionaries representing messages.

        Returns:
            Message: An OpenAI API message response.
        """

        # One chat completion choices to generate for each input message.
        params["n"] = 1

        response: OpenAIObject = OpenAIService.execute_chat_completion(params, messages)

        return OpenAIService.process_message_response(response)

    @staticmethod
    @retry_configurable()
    def execute_chat_completion(
        params: dict[str, Any],
        messages: list[dict[str, Any]],
    ) -> OpenAIObject:
        """Process a list of messages using the OpenAI API.

        Args:
            params (dict): Parameters for the OpenAI API.
            messages (list): A list of dictionaries representing messages.

        Returns:
            OpenAIObject: An OpenAIObject representing the response from the OpenAI API.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
        """
        # Build dictionary of parameters
        param_dict = {
            "api_key": params.get("api_key"),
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
        response: OpenAIObject = openai.ChatCompletion.create(**param_dict)  # type: ignore

        AppLogger.debug("Message response: %s", response)

        return response

    @staticmethod
    def process_embedding(
        params: dict[str, Any],
        text: Union[str, list[str]],
    ) -> list[dict[str, Any]]:
        """Create an embedding for the given text using the specified OpenAI model.

        Args:
            params (dict): Parameters for the OpenAI API.
            text (Union[str, list[str]]): The input text for which an embedding should be created.

        Returns:
            list: An OpenAI API embeddings
        """

        response: OpenAIObject = OpenAIService.execute_embeddings(params, text)

        return OpenAIService.process_embedding_response(response)

    @staticmethod
    @retry_configurable()
    def execute_embeddings(params: dict[str, Any], text: Union[str, list[str]]) -> OpenAIObject:
        """Create an embedding for the given text using the specified OpenAI model.

        Args:
            embedding (Embedding): The 'openai' module imported from the OpenAI package.
            params (dict): Parameters for the OpenAI API.
            text (Union[str, list[str]]): The input text for which an embedding should be created.

        Returns:
            OpenAIObject: An OpenAIObject representing the response from the OpenAI API.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
        """
        # Build dictionary of parameters
        param_dict = {
            "api_key": params.get("api_key"),
            "model": params.get("model"),
            "input": text,
        }

        # Remove None values from dictionary
        param_dict = {k: v for k, v in param_dict.items() if v is not None}

        response: OpenAIObject = openai.Embedding.create(**param_dict)  # type: ignore

        AppLogger.debug("Embedding response: %s", response)

        return response

    @staticmethod
    def process_embedding_response(response: Optional[OpenAIObject]) -> list[dict[str, Any]]:
        """Process the response from OpenAI API and retrieve the content"""
        if response and "data" in response:
            data: list[dict[str, Any]] = response.get("data", [])  # type: ignore
            if not isinstance(data, list):
                raise InvalidChatCompletionError("Invalid completion: data must be a list")
            if data:
                return data
        raise InvalidChatCompletionError("Invalid response from OpenAI API")

    @staticmethod
    def process_message_response(response: Optional[OpenAIObject]) -> Message:
        """Process the response from OpenAI API and retrieve the content
        from the first choice if it exists.

        Args:
            response (OpenAIObject): The response from OpenAI API.

        Returns:
            str: The content from the first choice if it exists, else None.

        Raises:
            InvalidChatCompletionError: Raised when the response is invalid.
        """
        role: Optional[str] = None
        content: Optional[str] = None

        if response and "choices" in response:
            choices: list[dict[str, dict[str, str]]] = response.get("choices", [])  # type: ignore
            if not isinstance(choices, list):
                raise InvalidChatCompletionError("Invalid completion: choices must be a list")
            if choices:
                choice: dict[str, dict[str, str]] = choices[0]  # Only take the first choice
                if choice and "message" in choice:
                    message: dict[str, str] = choice["message"]
                    if message and "content" in message:
                        content = message["content"]
                    if message and "role" in message:
                        role = message["role"]
                    if role and content:
                        return Message(role, content)
        raise InvalidChatCompletionError("Invalid response from OpenAI API")

    @staticmethod
    def process_prompt_response(response: Optional[OpenAIObject]) -> str:
        """Process the response from OpenAI API and retrieve the text
        from the first choice if it exists.

        Args:
            response (OpenAIObject): The response from OpenAI API, which
            is a dictionary that contains a key 'choices' with a list of
            dictionaries as its value. Each dictionary in the list
            contains a key 'text'.

        Returns:
            str: The text from the first choice if it exists, else None.

        Raises:
            InvalidCompletionError: Raised when the response is invalid.
        """
        if response and "choices" in response:
            choices: list[dict[str, str]] = response.get("choices", [])  # type: ignore
            if not isinstance(choices, list):
                raise InvalidCompletionError("Invalid completion: choices must be a list")
            if choices:
                choice: dict[str, str] = choices[0]  # Only take the first choice
                if choice and "text" in choice:
                    return choice["text"]
        raise InvalidCompletionError("Invalid response from OpenAI API")

    @staticmethod
    def process_embedding_get_bytes(params: dict[str, Any], text: str) -> bytes:
        """Create an embedding for the given text using the specified OpenAI model.

        Args:
            params (dict): Parameters for the OpenAI API.
            text (str): The input text for which an embedding should be created.
        Returns:
            bytes: The embedding converted to bytes.

        Raises:
            OpenAIError: Raised when all retry attempts have failed.
            TypeError: Raised when 'text' is a list of strings instead of a single string.
        """
        if isinstance(text, list):
            raise TypeError(
                "The 'text' parameter should be a single string, not a list of strings."
            )

        data: list[dict[str, Any]] = OpenAIService.process_embedding(params, text)

        embedding = data[0].get("embedding", None)

        if embedding is None:
            raise ValueError("'embedding' is None.")

        if not isinstance(embedding, list):
            raise TypeError("'embedding' should be a list.")

        result = np.array(embedding, dtype=np.float32)
        return result.tobytes()
