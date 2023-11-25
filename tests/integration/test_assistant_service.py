"""
Integration test for the Assistant OpenAI API.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import os

import pytest
from openai import AsyncOpenAI

from src.tekstack_assistant.service.assistant_service import OpenAIAssistantService

MODEL = "gpt-4-1106-preview"


@pytest.mark.asyncio
async def test_create_assistant(openai_client: AsyncOpenAI):
    """Test happy path to create assistant."""
    # Create Assistant
    assistant = await OpenAIAssistantService.create_retrieval_assistant(
        client=openai_client,
        model=MODEL,
        name="Platform Operations Assistant",
        description="This assistant is PlatformOps knowledge base.",
        instructions="You are PlatformOps expert.",
        file_ids=[],
    )

    # Create Thread
    thread = await OpenAIAssistantService.create_thread(client=openai_client)

    # Create Message
    message = await OpenAIAssistantService.create_message_text(
        client=openai_client, thread=thread, message="Explain PlatformOps to me."
    )

    assert message is not None

    # Create a Run
    run = await OpenAIAssistantService.create_thread_run(
        client=openai_client,
        assistant=assistant,
        thread=thread,
        instructions="Use technical language.",
    )

    response_message = await OpenAIAssistantService.response(
        client=openai_client, thread=thread, run=run
    )

    assert response_message is not None
    assert len(response_message) > 0

    deleted = await OpenAIAssistantService.delete_assistant(
        client=openai_client, assistant=assistant
    )
    assert deleted is True


@pytest.mark.asyncio
async def test_create_assistant_with_file(openai_client: AsyncOpenAI):
    """Test happy path to create assistant with a file."""
    # Get the data dir
    data_dir = os.path.join(os.path.dirname(__file__), "data")

    # Create file
    file_id = await OpenAIAssistantService.create_file(
        client=openai_client, file_path=os.path.join(data_dir, "platformops.pdf")
    )

    # Create Assistant
    assistant = await OpenAIAssistantService.create_retrieval_assistant(
        client=openai_client,
        model=MODEL,
        name="Platform Operations Assistant",
        description="This assistant is PlatformOps knowledge base.",
        instructions="You are PlatformOps expert.",
        file_ids=[file_id],
    )

    # Create Thread
    thread = await OpenAIAssistantService.create_thread(client=openai_client)

    # Create Message
    message = await OpenAIAssistantService.create_message_text(
        client=openai_client, thread=thread, message="Explain PlatformOps maturity model in detail."
    )

    assert message is not None

    # Create a Run
    run = await OpenAIAssistantService.create_thread_run(
        client=openai_client,
        assistant=assistant,
        thread=thread,
        instructions="The response should formulated technical audience.",
    )

    response_message = await OpenAIAssistantService.response(
        client=openai_client, thread=thread, run=run
    )

    assert response_message is not None
    assert len(response_message) > 0

    deleted_assistant = await OpenAIAssistantService.delete_assistant(
        client=openai_client, assistant=assistant
    )
    assert deleted_assistant is True
    deleted_file = await OpenAIAssistantService.delete_file(client=openai_client, file_id=file_id)
    assert deleted_file is True
