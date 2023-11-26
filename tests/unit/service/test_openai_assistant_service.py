"""
Unit test for the Utils module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import AsyncMock, create_autospec, mock_open

import pytest
from openai._exceptions import OpenAIError
from pytest_mock import MockerFixture

from src.tekstack_assistant.model.message import Message
from src.tekstack_assistant.service.assistant_service import OpenAIAssistantService


def test_create_async_client(mocker: MockerFixture):
    """Test creating client."""

    # Mock the AsyncOpenAI class
    mock_async_openai = mocker.patch("src.tekstack_assistant.service.assistant_service.AsyncOpenAI")

    # Test data
    test_api_key = "test_api_key"
    test_organization = "test_organization"

    # Call the static method
    OpenAIAssistantService.create_async_client(test_api_key, test_organization)

    # Check if AsyncOpenAI was initialized correctly
    mock_async_openai.assert_called_once_with(
        api_key=test_api_key, organization=test_organization, max_retries=6
    )


@pytest.mark.asyncio
async def test_create_retrieval_assistant(mocker: MockerFixture):
    """Test create retrieval assistant."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_async_openai_client.beta.assistants.create = mocker.AsyncMock()

    # Test data
    test_client = mock_async_openai_client
    test_name = "Test Assistant"
    test_instructions = "Test Instructions"
    test_description = "Test Description"
    test_model = "test-model"
    test_file_ids = ["file1", "file2"]

    # Call the static method
    result = await OpenAIAssistantService.create_retrieval_assistant(
        client=test_client,
        name=test_name,
        instructions=test_instructions,
        description=test_description,
        model=test_model,
        file_ids=test_file_ids,
    )

    # Assert that the mock was called correctly
    mock_async_openai_client.beta.assistants.create.assert_called_once_with(
        name=test_name,
        description=test_description,
        instructions=test_instructions,
        tools=[{"type": "retrieval"}],
        model=test_model,
        file_ids=test_file_ids,
    )


@pytest.mark.asyncio
async def test_delete_assistant(mocker: MockerFixture):
    """Test deleting assistant."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_async_openai_client.beta.assistants.delete = mocker.AsyncMock(
        return_value=mocker.Mock(deleted=True, id="test_id")
    )

    # Test data
    test_client = mock_async_openai_client
    test_assistant = mocker.Mock(id="test_id")

    # Call the static method
    result = await OpenAIAssistantService.delete_assistant(
        client=test_client, assistant=test_assistant
    )

    # Assert that the assistant was deleted
    assert result is True

    # Assert that the mock was called correctly
    mock_async_openai_client.beta.assistants.delete.assert_called_once_with("test_id")


@pytest.mark.asyncio
async def test_create_thread(mocker: MockerFixture):
    """Test creating a thread."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_async_openai_client.beta.threads.create = mocker.AsyncMock(return_value=mocker.Mock())

    # Test data
    test_client = mock_async_openai_client

    # Call the static method
    await OpenAIAssistantService.create_thread(client=test_client)

    # Assert that the mock was called correctly
    mock_async_openai_client.beta.threads.create.assert_called_once()


@pytest.mark.asyncio
async def test_create_message_text(mocker: MockerFixture):
    """Test create message text method."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_thread = mocker.Mock()
    mock_thread.id = "mock_thread_id"  # Set a mock thread ID

    # Set up a mock for the create method
    mock_async_openai_client.beta.threads.messages.create = mocker.AsyncMock()

    # Test data
    test_client = mock_async_openai_client
    test_thread = mock_thread
    test_message = "Hello, this is a test message"

    # Call the static method
    await OpenAIAssistantService.create_message_text(
        client=test_client, thread=test_thread, message=test_message
    )

    # Assert that the create method was called correctly
    mock_async_openai_client.beta.threads.messages.create.assert_called_once_with(
        thread_id="mock_thread_id", role="user", content="Hello, this is a test message"
    )


@pytest.mark.asyncio
async def test_create_thread_run(mocker: MockerFixture):
    """Test create thread run method."""

    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_assistant = mocker.Mock()
    mock_assistant.id = "mock_assistant_id"
    mock_thread = mocker.Mock()
    mock_thread.id = "mock_thread_id"

    # Set up a mock for the create method
    mock_async_openai_client.beta.threads.runs.create = mocker.AsyncMock()

    # Test data
    test_client = mock_async_openai_client
    test_assistant = mock_assistant
    test_thread = mock_thread
    test_instructions = "Test instructions"

    # Call the static method
    await OpenAIAssistantService.create_thread_run(
        client=test_client,
        assistant=test_assistant,
        thread=test_thread,
        instructions=test_instructions,
    )

    # Assert that the create method was called correctly
    mock_async_openai_client.beta.threads.runs.create.assert_called_once_with(
        thread_id="mock_thread_id",
        assistant_id="mock_assistant_id",
        instructions="Test instructions",
    )


@pytest.mark.asyncio
async def test_create_file_success(mocker: MockerFixture):
    """Test create file."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_async_openai_client.files.create = mocker.AsyncMock(
        return_value=mocker.Mock(id="mock_file_id")
    )
    mocker.patch("builtins.open", mock_open(read_data="file content"))

    # Test data
    test_client = mock_async_openai_client
    test_file_path = "test_file_path.txt"

    # Call the static method
    file_id = await OpenAIAssistantService.create_file(client=test_client, file_path=test_file_path)

    # Assert
    assert file_id == "mock_file_id"
    mock_async_openai_client.files.create.assert_called_once()


@pytest.mark.asyncio
async def test_create_file_not_found(mocker: MockerFixture):
    """Test create file with not found."""
    # Mock dependencies
    mocker.patch("builtins.open", side_effect=FileNotFoundError)

    # Test data
    test_client = mocker.Mock()
    test_file_path = "non_existent_file_path.txt"

    # Expect FileNotFoundError
    with pytest.raises(FileNotFoundError):
        await OpenAIAssistantService.create_file(client=test_client, file_path=test_file_path)


@pytest.mark.asyncio
async def test_delete_file_success(mocker: MockerFixture):
    """Test delete file."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_file_deleted = mocker.Mock(id="mock_file_id", deleted=True)
    mock_async_openai_client.files.delete = AsyncMock(return_value=mock_file_deleted)

    # Test data
    test_client = mock_async_openai_client
    test_file_id = "mock_file_id"

    # Call the static method
    result = await OpenAIAssistantService.delete_file(client=test_client, file_id=test_file_id)

    # Assert
    assert result is True
    mock_async_openai_client.files.delete.assert_called_once_with(file_id=test_file_id)


@pytest.mark.asyncio
async def test_delete_file_invalid_id(mocker: MockerFixture):
    """Test delete with invalid file ID."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_async_openai_client.files.delete = AsyncMock(side_effect=ValueError("Invalid file ID"))

    # Test data
    test_client = mock_async_openai_client
    test_file_id = "invalid_file_id"

    # Expect ValueError
    with pytest.raises(ValueError):
        await OpenAIAssistantService.delete_file(client=test_client, file_id=test_file_id)


@pytest.mark.asyncio
async def test_response_completed_run(mocker: MockerFixture):
    """Test response method happy path."""
    # Mock dependencies
    mock_async_openai_client = mocker.Mock()
    mock_thread = mocker.Mock(id="mock_thread_id")
    mock_run = mocker.Mock(id="mock_run_id")

    # Mock get_run_status to return 'completed'
    mocker.patch(
        "src.tekstack_assistant.service.assistant_service.OpenAIAssistantService.get_run_status",
        new=AsyncMock(return_value="completed"),
    )

    # Mock get_text_messages to return a list of messages
    mock_messages = [mocker.Mock(), mocker.Mock()]  # Create mock Message objects
    mocker.patch(
        "src.tekstack_assistant.service.assistant_service.OpenAIAssistantService.get_text_messages",
        new=AsyncMock(return_value=mock_messages),
    )

    # Test data
    test_client = mock_async_openai_client
    test_thread = mock_thread
    test_run = mock_run

    # Call the static method
    result = await OpenAIAssistantService.response(
        client=test_client, thread=test_thread, run=test_run
    )

    # Assert
    assert result == mock_messages


@pytest.mark.asyncio
async def test_get_run_status_completed(mocker: MockerFixture):
    """Test get run status happy path."""
    # Mock dependencies
    mock_client = mocker.Mock()
    mock_run = mocker.Mock(status="completed")
    mock_client.beta.threads.runs.retrieve = AsyncMock(return_value=mock_run)

    # Test data
    test_thread_id = "test_thread_id"
    test_run_id = "test_run_id"
    max_attempts = 5
    delay = 1

    # Call the static method
    status = await OpenAIAssistantService.get_run_status(
        mock_client, test_thread_id, test_run_id, max_attempts, delay
    )

    # Assert
    assert status == "completed"


@pytest.mark.asyncio
async def test_get_run_status_incomplete(mocker: MockerFixture):
    """Test get_run_status incomplete path."""
    # Mock dependencies
    mock_client = mocker.Mock()
    mock_run = mocker.Mock(status="running")
    mock_client.beta.threads.runs.retrieve = AsyncMock(return_value=mock_run)

    # Test data
    test_thread_id = "test_thread_id"
    test_run_id = "test_run_id"
    max_attempts = 3
    delay = 1  # set a shorter delay for test purposes

    # Call the static method
    status = await OpenAIAssistantService.get_run_status(
        mock_client, test_thread_id, test_run_id, max_attempts, delay
    )

    # Assert
    assert status == "incomplete"
    assert mock_client.beta.threads.runs.retrieve.call_count == max_attempts


@pytest.mark.asyncio
async def test_response_incomplete_run(mocker: MockerFixture):
    """Test response for incomplete run"""
    # Mock dependencies
    mock_client = mocker.Mock()
    mock_thread = mocker.Mock(id="test_thread_id")
    mock_run = mocker.Mock(id="test_run_id")

    # Simulate the get_run_status method returning 'incomplete'
    mocker.patch(
        "src.tekstack_assistant.service.assistant_service.OpenAIAssistantService.get_run_status",
        return_value="incomplete",
    )

    # Call the static method
    response = await OpenAIAssistantService.response(mock_client, mock_thread, mock_run)

    # Assert
    assert response == []
    OpenAIAssistantService.get_run_status.assert_called_once_with(
        mock_client, mock_thread.id, mock_run.id, 20, 5
    )


@pytest.mark.asyncio
async def test_get_text_messages_success(mocker: MockerFixture):
    """Test get text message."""

    # Create mock messages
    mocked_messages = [
        mocker.Mock(
            role="assistant",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="Test Message"))],
        ),
    ]

    # Create an async generator function to simulate the messages
    async def async_gen():
        for message in mocked_messages:
            yield message

    # Create a mock for the client
    mock_client = mocker.MagicMock()
    mock_client.beta.threads.messages.list = create_autospec(
        lambda thread_id, order: async_gen(), return_value=async_gen()
    )

    # Test data
    test_thread_id = "test_thread_id"

    # Call the static method
    messages = await OpenAIAssistantService.get_text_messages(mock_client, test_thread_id)

    # Assert
    assert len(messages) == 1
    assert messages[0].content == "Test Message"


@pytest.mark.asyncio
async def test_get_text_messages_openai_error(mocker: MockerFixture):
    """Test list message failing with error."""

    # Create an async generator function to simulate the messages
    async def async_gen():
        for message in []:
            yield message

    # Mock dependencies to raise OpenAIError when calling the API
    mock_client = mocker.Mock()
    mock_client.beta.threads.messages.list = create_autospec(
        lambda thread_id, order: async_gen(), side_effect=OpenAIError
    )

    # Test data
    test_thread_id = "test_thread_id"

    # Assert that OpenAIError is raised
    with pytest.raises(OpenAIError):
        await OpenAIAssistantService.get_text_messages(mock_client, test_thread_id)


@pytest.mark.asyncio
async def test_get_text_messages_with_various_roles(mocker: MockerFixture):
    # Create mock data
    mocked_messages = [  # desc order
        mocker.Mock(
            role="assistant",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="Assistant message 2"))],
        ),
        mocker.Mock(
            role="user",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="User message"))],
        ),
        mocker.Mock(
            role="assistant",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="Assistant message 1"))],
        ),
    ]

    # Create an async generator function to simulate the messages
    async def async_gen():
        for message in mocked_messages:
            yield message

    # Create a mock for the client
    mock_client = mocker.MagicMock()
    mock_client.beta.threads.messages.list = create_autospec(
        lambda thread_id, order: async_gen(), return_value=async_gen()
    )

    # Test data
    test_thread_id = "test_thread_id"

    # Call the function under test
    messages = await OpenAIAssistantService.get_text_messages(mock_client, test_thread_id)

    # Assertions
    assert isinstance(messages, list)
    assert len(messages) == 1
    assert all(isinstance(message, Message) for message in messages)
    assert messages[0].content == "Assistant message 2"


@pytest.mark.asyncio
async def test_get_text_messages_with_various_roles_mulitple_assistant_messages(
    mocker: MockerFixture,
):
    # Create mock data
    mocked_messages = [  # desc order
        mocker.Mock(
            role="assistant",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="Assistant message 2 - 2"))],
        ),
        mocker.Mock(
            role="assistant",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="Assistant message 2 - 1"))],
        ),
        mocker.Mock(
            role="user",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="User message"))],
        ),
        mocker.Mock(
            role="assistant",
            content=[mocker.Mock(type="text", text=mocker.Mock(value="Assistant message 1"))],
        ),
    ]

    # Create an async generator function to simulate the messages
    async def async_gen():
        for message in mocked_messages:
            yield message

    # Create a mock for the client
    mock_client = mocker.MagicMock()
    mock_client.beta.threads.messages.list = create_autospec(
        lambda thread_id, order: async_gen(), return_value=async_gen()
    )

    # Test data
    test_thread_id = "test_thread_id"

    # Call the function under test
    messages = await OpenAIAssistantService.get_text_messages(mock_client, test_thread_id)

    # Assertions
    assert isinstance(messages, list)
    assert len(messages) == 2
    assert all(isinstance(message, Message) for message in messages)
    assert messages[0].content == "Assistant message 2 - 1"
    assert messages[1].content == "Assistant message 2 - 2"
