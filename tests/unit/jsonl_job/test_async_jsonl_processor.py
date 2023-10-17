"""
Description: Unit test for the AsyncJSONLProcessor.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio
import json
import logging
from asyncio import Event, TimeoutError
from typing import Any, Optional, Type
from unittest.mock import ANY, AsyncMock, MagicMock, patch

import pytest
import tiktoken
from aiolimiter import AsyncLimiter
from pytest import FixtureRequest

from src.tekstack_assistant.job.embeddings.job_config import Config, StatusTracker
from src.tekstack_assistant.job.embeddings.job_utils import CustomClientResponseError, TokenLimiter
from src.tekstack_assistant.job.embeddings.jsonl_job import AsyncJSONLProcessor
from src.tekstack_assistant.job.embeddings.jsonl_job_schema import (
    RequestJSONLSchema,
    ResponseFailedJSONLSchema,
    ResponseJSONLSchema,
)
from src.tekstack_assistant.job.embeddings.token_counter import RequestTokenCounter

TEST_ENCODING = tiktoken.get_encoding("cl100k_base")


class MockPostContextManager:
    """
    A mock context manager for the AsyncJSONLProcessor.

    This context manager is designed to simulate the behavior of an async context
    manager that would typically be used to send POST requests in AsyncJSONLProcessor.
    Instead of making a real network request, it returns a mock response.

    Attributes:
        mock_response (AsyncMock): The mock response object to be returned when the
            context manager is entered.
        headers (Dict[str, str]): The mock headers, simulating headers like content type.
    """

    def __init__(self, mock_response: AsyncMock, headers: Optional[dict[str, str]] = None) -> None:
        """Initialize the mock context manager with a given mock response."""
        self.mock_response = mock_response
        self.mock_response.headers = headers or {}

    async def __aenter__(self) -> AsyncMock:
        """
        Enter the context manager and return the mock response.

        Returns:
            AsyncMock: The mock response object.
        """
        return self.mock_response

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc: Optional[BaseException],
        tb: Optional[Any],
    ) -> None:
        """Exit the context manager. This method does not perform any action."""
        pass


class MockAsyncFile:
    """
    A mock asynchronous file object.

    This mock class simulates the behavior of an async file object, specifically
    designed for reading lines from a list of strings, one by one. It's useful for
    tests that require non-blocking file reads without accessing the file system.

    Attributes:
        lines (list[str]): The list of lines (strings) that this mock file contains.
    """

    def __init__(self, lines: list[str]) -> None:
        """Initialize the mock async file with a list of lines."""
        self.lines = lines[:]

    async def __aenter__(self) -> "MockAsyncFile":
        """
        Enter the context manager and return the mock file object itself.

        Returns:
            MockAsyncFile: The mock file object.
        """
        return self

    async def __aexit__(self, *args: Any, **kwargs: Any) -> None:
        """Exit the context manager. This method does not perform any action."""
        pass

    def __aiter__(self) -> "MockAsyncFile":
        """
        Return the mock file object as an asynchronous iterator.

        Returns:
            MockAsyncFile: The mock file object.
        """
        return self

    async def __anext__(self) -> str:
        """
        Return the next line from the file. Raises StopAsyncIteration if no lines left.

        Returns:
            str: The next line from the file.

        Raises:
            StopAsyncIteration: If there are no more lines left to read.
        """
        try:
            return self.lines.pop(0)
        except IndexError:
            raise StopAsyncIteration


class MockAsyncWriteFile:
    """
    A mock asynchronous file object designed to mimic the behavior of an asynchronous
    file writer. Instead of writing data to an actual file, it stores the data in memory.

    Attributes:
        contents (List[str]): List of strings that store the data written to the file.
    """

    def __init__(self) -> None:
        """Initialize an empty list to hold written contents."""
        self.contents: list[str] = []

    async def __aenter__(self) -> "MockAsyncWriteFile":
        """
        Enter the async context manager. Returns the current instance of the mock file.

        Returns:
            MockAsyncWriteFile: The current instance of the mock file.
        """
        return self

    async def __aexit__(self, *args: Any, **kwargs: Any) -> None:
        """Exit the async context manager. No special cleanup is needed in this mock."""
        pass

    async def write(self, data: str) -> None:
        """
        Mimics the asynchronous write operation. Appends data to the in-memory contents.

        Args:
            data (str): The data string to be "written" (stored in memory).
        """
        self.contents.append(data)


@pytest.fixture
def config(request: FixtureRequest) -> Config:
    """A fixture for a Config object."""
    return Config(
        api_key=request.param.get("api_key", "test_key"),
        url=request.param.get("url", "http://test.url/v1/embeddings"),
        encoding=request.param.get("encoding", TEST_ENCODING),
        requests_rate_limit_requests=request.param.get("requests_rate_limit_requests", 400),
        requests_rate_limit_window=request.param.get("requests_rate_limit_window", 60),
        tokens_rate_limit=request.param.get("tokens_rate_limit", 250000),
        tokens_rate_limit_window=request.param.get("tokens_rate_limit_window", 60),
        request_queue_maxsize=request.param.get("request_queue_maxsize", 400),
        result_queue_maxsize=request.param.get("result_queue_maxsize", 400),
        failed_queue_maxsize=request.param.get("failed_queue_maxsize", 400),
        retry_queue_maxsize=request.param.get("retry_queue_maxsize", 400),
        num_workers=request.param.get("num_workers", 15),
        input_file=request.param.get("input_file", "custom_requests.jsonl"),
        output_file=request.param.get("output_file", "custom_results.jsonl"),
        max_retries=request.param.get("max_retries", 5),
        retry_delay=request.param.get("retry_delay", 5),
        logging_interval=request.param.get("logging_interval", 120),
        logger=request.param.get("logger", logging.getLogger(__name__)),
        failed_queue_timeout=request.param.get("failed_queue_timeout", 30),
    )


@pytest.fixture
def processor(config: Config) -> AsyncJSONLProcessor:
    return AsyncJSONLProcessor(config)


@pytest.mark.parametrize("config", [{}], indirect=True)
def test_asyncjsonlprocessor_init(processor: AsyncJSONLProcessor, config: Config) -> None:
    """Test the initialization of the AsyncJSONLProcessor class."""

    # Assert that the attributes are correctly set up
    assert isinstance(processor.request_token_counter, RequestTokenCounter)
    assert processor.input_file == "custom_requests.jsonl"
    assert processor.output_file == "custom_results.jsonl"
    assert processor.failed_file == "custom_results.failed.jsonl"
    assert isinstance(processor.request_limiter, AsyncLimiter)
    assert isinstance(processor.token_limiter, TokenLimiter)
    assert processor.request_queue.maxsize == 400
    assert processor.result_queue.maxsize == 400
    assert processor.failed_queue.maxsize == 400
    assert processor.retry_queue.maxsize == 400
    assert processor.max_retries == 5
    assert processor.retry_delay == 5
    assert processor.url == "http://test.url/v1/embeddings"
    assert processor.headers == {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {config.api_key}",
    }
    assert isinstance(processor.status_tracker, StatusTracker)
    assert processor.logging_interval == 120


@pytest.mark.parametrize("config", [{}], indirect=True)
def test_asyncjsonlprocessor_init_default_logger(processor: AsyncJSONLProcessor):
    """Test the initialization of the AsyncJSONLProcessor class with a default logger."""

    assert processor.logger.name == "tests.unit.jsonl_job.test_async_jsonl_processor"


@pytest.mark.parametrize("config", [{"logger": logging.getLogger("custom_logger")}], indirect=True)
def test_asyncjsonlprocessor_init_custom_logger(processor: AsyncJSONLProcessor, config: Config):
    """Test the initialization of the AsyncJSONLProcessor class with a custom logger."""

    processor = AsyncJSONLProcessor(config)
    assert processor.logger == config.logger


@pytest.mark.parametrize("config", [{}], indirect=True)
def test_asyncjsonlprocessor_init_failed_file_property(processor: AsyncJSONLProcessor):
    """Test the initialization of the AsyncJSONLProcessor class with a custom failed file."""

    assert processor.failed_file == "custom_results.failed.jsonl"


@pytest.mark.parametrize("config", [{"api_key": "test_key"}], indirect=True)
def test_asyncjsonlprocessor_init_headers(processor: AsyncJSONLProcessor):
    """Test the initialization of the AsyncJSONLProcessor class with custom headers."""

    assert processor.headers["Authorization"] == "Bearer test_key"


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_reader(processor: AsyncJSONLProcessor):
    """Test the reader method of the AsyncJSONLProcessor class."""

    # Define sample data to simulate the content of the JSONL file.
    sample_data = [
        {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of France?",
            "name": "test.pdf",
            "chunk_id": 1,
        },
        {
            "row_id": 2,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of Germany?",
            "name": "test.pdf",
            "chunk_id": 2,
        },
    ]
    mock_lines = [json.dumps(item) for item in sample_data]

    # The mock for async_open to replace the real async file open function.
    def mock_async_open(*args, **kwargs):
        return MockAsyncFile(mock_lines)

    # Mock the Event class to check if it's set method gets called.
    mock_event = MagicMock(spec=Event)
    processor.end_of_file = mock_event

    # Replace the real async_open with our mock.
    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        await processor.reader(RequestJSONLSchema())
        mock_event.set.assert_called_once()  # Assert that the end of file event is set.

        # Check if there are any items in the failed_queue
        if not processor.failed_queue.empty():
            # You can either raise an exception or use an assert statement
            raise Exception("There were errors during processing.")

    # Check that each line from the mock file was processed and added to the request queue.
    for item in sample_data:
        from_queue = await processor.request_queue.get()
        assert from_queue[0] == item
        assert from_queue[1] == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_reader_invalid_jsonl(processor: AsyncJSONLProcessor):
    """
    Test the reader method of the AsyncJSONLProcessor class with invalid JSONL.
    This test checks how the method handles invalid JSONL lines.
    """

    mock_lines = [
        "This is not a valid JSONL line.",
        '{ "row_id": 1, "model": "gpt-3.5-turbo", "input": "What is the capital of France?", "name": "test.pdf","chunk_id": 1}',
    ]

    # The mock for async_open to replace the real async file open function.
    def mock_async_open(*args: Any, **kwargs: Any):
        return MockAsyncFile(mock_lines)

    # Mock the Event class to capture the set method call
    mock_event = MagicMock(spec=Event)
    processor.end_of_file = mock_event

    # Mock the logger to capture log messages
    with patch.object(
        processor, "logger", new_callable=MagicMock(spec=logging.Logger)
    ) as mock_logger:
        with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
            await processor.reader(RequestJSONLSchema())

            # Check if the logger was called with the expected error messages
            mock_logger.exception.assert_called_with(
                "Error processing line: %s. Error: %s", mock_lines[0], ANY
            )

            # Check if the set method of the end_of_file
            # event was called
            mock_event.set.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_reader_missing_fields(processor: AsyncJSONLProcessor):
    """Test the reader method of the AsyncJSONLProcessor class with missing field."""

    mock_lines = [
        json.dumps(
            {
                "row_id": "1",
                "model": "gpt-3.5-turbo",
                "name": "test.pdf",
                "chunk_id": 1,
            }
        )
    ]  # Missing 'input' field

    # The mock for async_open to replace the real async file open function.
    def mock_async_open(*args: Any, **kwargs: Any):
        return MockAsyncFile(mock_lines)

    # Mock the Event class to capture the set method call
    mock_event = MagicMock(spec=Event)
    processor.end_of_file = mock_event

    with patch.object(
        processor, "logger", new_callable=MagicMock(spec=logging.Logger)
    ) as mock_logger:
        with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
            await processor.reader(RequestJSONLSchema())

            # Check if the logger was called with the expected error messages
            mock_logger.exception.assert_called_with(
                "Error processing line: %s. Error: %s",
                mock_lines[0],
                "{'input': ['Missing data for required field.']}",
            )
            # Check if the set method of the end_of_file
            # event was called
            mock_event.set.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_reader_empty_file(processor: AsyncJSONLProcessor):
    """Test the reader method of the AsyncJSONLProcessor class with an empty file."""

    mock_lines = []

    # The mock for async_open to replace the real async file open function.
    def mock_async_open(*args: Any, **kwargs: Any):
        return MockAsyncFile(mock_lines)

    # Mock the Event class to capture the set method call
    mock_event = MagicMock(spec=Event)
    processor.end_of_file = mock_event

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        await processor.reader(RequestJSONLSchema())
        assert processor.request_queue.empty()

        # Check if the set method of the end_of_file
        # event was called
        mock_event.set.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_reader_file_not_found(processor: AsyncJSONLProcessor):
    """Test the reader method of the AsyncJSONLProcessor class with a non-existent file."""

    with pytest.raises(FileNotFoundError):
        await processor.reader(RequestJSONLSchema())


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{"request_queue_maxsize": 2}], indirect=True)
async def test_asyncjsonlprocessor_reader_max_queue_size(processor: AsyncJSONLProcessor):
    """Test the max queue size of the AsyncJSONLProcessor class."""

    sample_data = [
        {
            "row_id": i,
            "model": "gpt-3.5-turbo",
            "input": f"Question {i}?",
            "name": "test.pdf",
            "chunk_id": 1,
        }
        for i in range(5)
    ]
    mock_lines = [json.dumps(item) for item in sample_data]

    # The mock for async_open to replace the real async file open function.
    def mock_async_open(*args: Any, **kwargs: Any):
        return MockAsyncFile(mock_lines)

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        try:
            # Run the reader method with a timeout
            await asyncio.wait_for(processor.reader(RequestJSONLSchema()), timeout=1)
        except asyncio.TimeoutError:
            # If a timeout occurs, it means the queue was full and the reader method was blocked
            pass

    assert processor.request_queue.qsize() == processor.request_queue.maxsize


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_writer(processor: AsyncJSONLProcessor):
    """Test the writer method of the AsyncJSONLProcessor class."""

    # Sample data to mock the result queue content
    sample_data = [
        {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of France?",
            "name": "test.pdf",
            "chunk_id": 1,
            "embedding": [1.0, 2.0],
        },
        {
            "row_id": 2,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of Germany?",
            "name": "test.pdf",
            "chunk_id": 1,
            "embedding": [1.0, 2.0],
        },
    ]
    # Convert sample data to JSONL lines format
    mock_lines = [json.dumps(item) + "\n" for item in sample_data]

    # Populate the result queue with the sample data
    for item in sample_data:
        await processor.result_queue.put(item)

    # Mock asynchronous file object for async_open
    mock_file = MockAsyncWriteFile()

    def mock_async_open(*args: Any, **kwargs: Any):
        return mock_file

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        # Run the writer method for a short duration
        writer_task = asyncio.create_task(
            processor.writer(processor.result_queue, processor.output_file, ResponseJSONLSchema())
        )
        await asyncio.sleep(0.1)  # Allow some time for the writer to process items
        writer_task.cancel()  # Cancel the writer task to stop it

    # Assert that the mock file's write method was called with the correct data
    assert set(mock_lines) == set(mock_file.contents)


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_writer_invalid_data(processor: AsyncJSONLProcessor):
    """Test the writer method with invalid data in the result queue."""

    # Sample invalid data
    invalid_data = {
        "row_id": "invalid_id",  # This should be an integer
        "model": "gpt-3.5-turbo",
        "input": "Invalid data test",
    }

    await processor.result_queue.put(invalid_data)

    # Mock asynchronous file object for async_open
    mock_file = MockAsyncWriteFile()

    def mock_async_open(*args: Any, **kwargs: Any):
        return mock_file

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        writer_task = asyncio.create_task(
            processor.writer(processor.result_queue, processor.output_file, ResponseJSONLSchema())
        )
        await asyncio.sleep(0.1)
        writer_task.cancel()

    # Assert that the invalid data was added to the failed queue
    failed_item = await processor.failed_queue.get()
    assert "error" in failed_item
    assert "Validation errors:" in failed_item["error"]


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_writer_empty_queue(processor: AsyncJSONLProcessor):
    """Test the writer method with an empty result queue."""

    # Mock asynchronous file object for async_open
    mock_file = MockAsyncWriteFile()

    def mock_async_open(*args: Any, **kwargs: Any):
        return mock_file

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        with patch.object(processor.logger, "info") as mock_logger:
            writer_task = asyncio.create_task(
                processor.writer(
                    processor.result_queue, processor.output_file, ResponseJSONLSchema()
                )
            )
            await asyncio.sleep(6)  # Allow more time than the timeout to trigger the logging
            writer_task.cancel()

    # Assert that the logger's info method was called with the correct message
    mock_logger.assert_any_call("No data in %s for %s seconds. Continuing...", "result queue", 5)


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_writer_failed(processor: AsyncJSONLProcessor):
    """Test the writer method of the AsyncJSONLProcessor class."""

    # Sample data to mock the failed queue content
    sample_failed_data = [
        {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "Failed request 1",
            "name": "test.pdf",
            "chunk_id": 1,
            "error": "Some error message 1",
        },
        {
            "row_id": 2,
            "model": "gpt-3.5-turbo",
            "input": "Failed request 2",
            "name": "test.pdf",
            "chunk_id": 1,
            "error": "Some error message 2",
        },
    ]
    mock_failed_lines = [json.dumps(item) + "\n" for item in sample_failed_data]

    # Populate the failed queue with the sample data
    for item in sample_failed_data:
        await processor.failed_queue.put(item)

    # Mock asynchronous file object for async_open
    mock_file = MockAsyncWriteFile()

    def mock_async_open(*args: Any, **kwargs: Any):
        return mock_file

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        # Run the writer_failed method for a short duration
        writer_failed_task = asyncio.create_task(
            processor.writer(
                processor.failed_queue, processor.failed_file, ResponseFailedJSONLSchema()
            )
        )
        await asyncio.sleep(0.1)  # Allow some time for the writer to process items
        writer_failed_task.cancel()  # Cancel the writer task to stop it

    # Assert that the mock file's write method was called with the correct data
    assert set(mock_failed_lines) == set(mock_file.contents)


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_writer_failed_invalid_data(processor: AsyncJSONLProcessor):
    """Test the writer method with invalid data in the failed queue."""

    # Sample data with missing 'error' field
    invalid_data = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "Failed request 1",
    }

    await processor.failed_queue.put(invalid_data)

    with patch.object(processor.logger, "error") as mock_logger:
        writer_failed_task = asyncio.create_task(
            processor.writer(
                processor.failed_queue, processor.failed_file, ResponseFailedJSONLSchema()
            )
        )
        await asyncio.sleep(0.1)
        writer_failed_task.cancel()

        mock_logger.assert_called_once()  # Ensure that the logger's error method was called


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{"failed_queue_timeout": 1}], indirect=True)
async def test_asyncjsonlprocessor_writer_failed_empty_queue(processor: AsyncJSONLProcessor):
    """Test the writer method with an empty failed queue."""

    with patch.object(processor.logger, "info") as mock_logger:
        writer_failed_task = asyncio.create_task(
            processor.writer(
                processor.failed_queue, processor.failed_file, ResponseFailedJSONLSchema()
            )
        )
        await asyncio.sleep(2)  # Wait for more than the timeout duration
        writer_failed_task.cancel()

        mock_logger.assert_any_call(
            "No data in %s for %s seconds. Continuing...", "failed queue", 1
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_writer_failed_mixed_data(processor: AsyncJSONLProcessor):
    """Test the writer_failed method with both valid and invalid data in the failed queue."""

    valid_data = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "Failed request 1",
        "name": "test.pdf",
        "chunk_id": 1,
        "error": "Some error message 1",
    }

    invalid_data = {
        "row_id": 2,
        "model": "gpt-3.5-turbo",
        "input": "Failed request 2",
        "name": "test.pdf",
        "chunk_id": 1,
    }

    await processor.failed_queue.put(valid_data)
    await processor.failed_queue.put(invalid_data)

    # Mock asynchronous file object for async_open
    mock_file = MockAsyncWriteFile()

    def mock_async_open(*args: Any, **kwargs: Any):
        return mock_file

    with patch("src.tekstack_assistant.job.embeddings.jsonl_job.async_open", mock_async_open):
        with patch.object(processor.logger, "error") as mock_logger:
            writer_failed_task = asyncio.create_task(
                processor.writer(
                    processor.failed_queue, processor.failed_file, ResponseFailedJSONLSchema()
                )
            )
            await asyncio.sleep(0.1)
            writer_failed_task.cancel()

            mock_logger.assert_called_once()  # Ensure that the logger's error method was called

    # Assert that the mock file's write method was called with the correct data
    assert set([json.dumps(valid_data) + "\n"]) == set(mock_file.contents)


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_missing_error_key(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response when the error key is missing."""

    error = CustomClientResponseError(status=400, response_data={}, request_info={}, history="")
    result = await processor.handle_error_response(error, 0, {})

    assert result == "Error: 'error' not found in response body. Status: 400, data: {}"


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_rate_limit_with_retries(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response for rate limit error with retries left."""

    error_data = {"error": {"message": "Rate limit exceeded"}}
    error = CustomClientResponseError(
        status=429, response_data=error_data, request_info={}, history=""
    )
    result = await processor.handle_error_response(error, 1, {})

    assert result is None
    assert processor.retry_queue.qsize() == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{"max_retries": 1}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_rate_limit_no_retries(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response for rate limit error with no retries left."""

    error_data = {"error": {"message": "Rate limit exceeded"}}
    error = CustomClientResponseError(
        status=429, response_data=error_data, request_info={}, history=""
    )
    result = await processor.handle_error_response(error, 2, {})

    assert result == (
        "Error: Rate limit retries reached. Status: 429, "
        "data: {'error': {'message': 'Rate limit exceeded'}}"
    )
    assert processor.retry_queue.qsize() == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_non_rate_limit(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response for non-rate limit error."""

    error_data = {"error": {"message": "Some other error"}}
    error = CustomClientResponseError(
        status=400, response_data=error_data, request_info={}, history=""
    )
    result = await processor.handle_error_response(error, 0, {})

    assert (
        result
        == "Error: Non-recoverable. Status: 400, data: {'error': {'message': 'Some other error'}}"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_non_rate_limit_429(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response for 429 status but not a rate limit error."""

    error_data = {"error": {"message": "Some other 429 error"}}
    error = CustomClientResponseError(
        status=429, response_data=error_data, request_info={}, history=""
    )
    result = await processor.handle_error_response(error, 0, {})

    assert (
        result
        == "Error: Rate limit. Status: 429, data: {'error': {'message': 'Some other 429 error'}}"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_non_429_error(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response for non-429 status code."""

    error_data = {"error": {"message": "Bad request"}}
    error = CustomClientResponseError(
        status=400, response_data=error_data, request_info={}, history=""
    )
    result = await processor.handle_error_response(error, 0, {})

    assert (
        result == "Error: Non-recoverable. Status: 400, data: {'error': {'message': 'Bad request'}}"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_handle_error_response_with_additional_fields(
    processor: AsyncJSONLProcessor,
):
    """Test handle_error_response with additional error fields."""

    error_data = {
        "error": {
            "message": "Bad request",
            "code": "bad_request",
            "type": "client_error",
            "param": "input_data",
        }
    }
    error = CustomClientResponseError(
        status=400, response_data=error_data, request_info={}, history=""
    )
    result = await processor.handle_error_response(error, 0, {})

    assert result == (
        "Error: Non-recoverable. Status: 400, data: {'error': {'message': "
        "'Bad request', 'code': 'bad_request', 'type': 'client_error', 'param': 'input_data'}}"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_post_payload_successful_request(processor: AsyncJSONLProcessor):
    """Test post_payload for a successful POST request."""

    # Mock the response object
    mock_response = AsyncMock()
    mock_response.ok = True
    mock_response.json.return_value = {"result": "success"}

    mock_session = MagicMock()
    mock_session.post.return_value = MockPostContextManager(mock_response)

    # Mock the request_limiter
    mock_request_limiter = AsyncMock()
    mock_request_limiter.__aenter__ = AsyncMock()
    processor.request_limiter = mock_request_limiter

    # Mock the request_token_counter
    mock_token_counter = MagicMock()
    mock_token_counter.count_embeddings_request_tokens.return_value = 10
    processor.request_token_counter = mock_token_counter

    # Mock the token_limiter
    mock_token_limiter = AsyncMock()
    mock_token_limiter.acquire_tokens = AsyncMock()
    processor.token_limiter = mock_token_limiter

    # Mock the status_tracker
    mock_status_tracker = MagicMock()
    processor.status_tracker = mock_status_tracker

    result = await processor.post_payload(mock_session, {"input": "test"})

    assert result == {"result": "success"}
    mock_status_tracker.log_successful_request.assert_called_once()
    processor.token_limiter.acquire_tokens.assert_called_once_with(10)
    processor.request_limiter.__aenter__.assert_called_once()
    processor.request_limiter.__aexit__.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_post_payload_non_ok_json_response(
    processor: AsyncJSONLProcessor,
):
    """Test post_payload for a non-OK status code with JSON response."""

    # Mock the response object
    mock_response = AsyncMock()
    mock_response.ok = False
    mock_response.status = 400
    mock_response.reason = "Bad Request"
    mock_response.headers = {}
    mock_response.json.return_value = {"error": "Invalid input"}

    mock_session = MagicMock()
    mock_session.post.return_value = MockPostContextManager(
        mock_response, {"Content-Type": "application/json"}
    )

    # Mock the request_limiter
    mock_request_limiter = AsyncMock()
    mock_request_limiter.__aenter__ = AsyncMock()
    processor.request_limiter = mock_request_limiter

    # Mock the request_token_counter
    mock_token_counter = MagicMock()
    mock_token_counter.count_embeddings_request_tokens.return_value = (
        10  # or any other number you want
    )
    processor.request_token_counter = mock_token_counter

    # Mock the token_limiter
    mock_token_limiter = AsyncMock()
    mock_token_limiter.acquire_tokens = AsyncMock()
    processor.token_limiter = mock_token_limiter

    # Mock the status_tracker
    mock_status_tracker = MagicMock()
    processor.status_tracker = mock_status_tracker

    with pytest.raises(CustomClientResponseError) as exc_info:
        await processor.post_payload(mock_session, {"input": "test"})

    assert exc_info.value.status == 400
    assert exc_info.value.message == "Bad Request"
    assert exc_info.value.response_data == {"error": "Invalid input"}
    mock_status_tracker.log_successful_request.assert_not_called()
    processor.token_limiter.acquire_tokens.assert_called_once_with(10)
    processor.request_limiter.__aenter__.assert_called_once()
    processor.request_limiter.__aexit__.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_post_payload_non_ok_text_response(
    processor: AsyncJSONLProcessor,
):
    """Test post_payload for a non-OK status code with plain text response."""

    # Mock the response object
    mock_response = AsyncMock()
    mock_response.ok = False
    mock_response.status = 400
    mock_response.reason = "Bad Request"
    mock_response.headers = {"Content-Type": "text/plain"}
    mock_response.text.return_value = "Invalid input"

    mock_session = MagicMock()
    mock_session.post.return_value = MockPostContextManager(mock_response)

    # Mock the request_limiter
    mock_request_limiter = AsyncMock()
    mock_request_limiter.__aenter__ = AsyncMock()
    processor.request_limiter = mock_request_limiter

    # Mock the request_token_counter
    mock_token_counter = MagicMock()
    mock_token_counter.count_embeddings_request_tokens.return_value = (
        10  # or any other number you want
    )
    processor.request_token_counter = mock_token_counter

    # Mock the token_limiter
    mock_token_limiter = AsyncMock()
    mock_token_limiter.acquire_tokens = AsyncMock()
    processor.token_limiter = mock_token_limiter

    # Mock the status_tracker
    mock_status_tracker = MagicMock()
    processor.status_tracker = mock_status_tracker

    with pytest.raises(CustomClientResponseError) as exc_info:
        await processor.post_payload(mock_session, {"input": "test"})

    assert exc_info.value.status == 400
    assert exc_info.value.message == "Bad Request"
    assert exc_info.value.response_data == "Invalid input"
    mock_status_tracker.log_successful_request.assert_not_called()
    processor.token_limiter.acquire_tokens.assert_called_once_with(10)
    processor.request_limiter.__aenter__.assert_called_once()
    processor.request_limiter.__aexit__.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_post_payload_exception_while_processing(
    processor: AsyncJSONLProcessor,
):
    """Test post_payload that raises an exception while processing the response."""

    # Mock the response object
    mock_response = AsyncMock()
    mock_response.ok = True
    mock_response.json.side_effect = Exception("JSON parsing error")

    # Mock the session.post method

    mock_session = MagicMock()
    mock_session.post.return_value = MockPostContextManager(mock_response)

    # Mock the request_limiter
    mock_request_limiter = AsyncMock()
    mock_request_limiter.__aenter__ = AsyncMock()
    processor.request_limiter = mock_request_limiter

    # Mock the request_token_counter
    mock_token_counter = MagicMock()
    mock_token_counter.count_embeddings_request_tokens.return_value = (
        10  # or any other number you want
    )
    processor.request_token_counter = mock_token_counter

    # Mock the token_limiter
    mock_token_limiter = AsyncMock()
    mock_token_limiter.acquire_tokens = AsyncMock()
    processor.token_limiter = mock_token_limiter

    # Mock the status_tracker
    mock_status_tracker = MagicMock()
    processor.status_tracker = mock_status_tracker

    with pytest.raises(Exception) as exc_info:
        await processor.post_payload(mock_session, {"input": "test"})

    assert str(exc_info.value) == "JSON parsing error"
    mock_status_tracker.log_successful_request.assert_not_called()
    processor.token_limiter.acquire_tokens.assert_called_once_with(10)
    processor.request_limiter.__aenter__.assert_called_once()
    processor.request_limiter.__aexit__.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_successful_request(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue for a successful request processing."""

    # Mock the post_payload method to return a successful response
    mock_response = {"result": "success", "data": [{"embedding": "mock_embedding"}]}
    processor.post_payload = AsyncMock(return_value=mock_response)

    # Populate the request queue with a sample request
    sample_request = {"input": "test"}
    await processor.request_queue.put((sample_request, 0))

    mock_session = AsyncMock()

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    # Assert that the result queue contains the expected response
    result = await processor.result_queue.get()
    assert result == {
        "embedding": "mock_embedding",
        "input": "test",
        "model": None,
        "row_id": None,
        "name": None,
        "chunk_id": None,
    }
    assert processor.end_of_requests.is_set()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_custom_client_response_error(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue when a CustomClientResponseError is raised."""

    # Mock the post_payload method to raise a CustomClientResponseError
    mock_error = CustomClientResponseError(
        status=400, response_data={}, request_info={}, history=""
    )
    processor.post_payload = AsyncMock(side_effect=mock_error)

    # Mock the handle_error_response method to return an error message
    error_message = "Test error"
    processor.handle_error_response = AsyncMock(return_value=error_message)

    # Populate the request queue with a sample request
    sample_request = {"input": "test"}
    await processor.request_queue.put((sample_request, 0))

    mock_session = AsyncMock()

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    # Assert that the failed queue contains the expected error
    failed_item = await processor.failed_queue.get()
    assert failed_item["error"] == error_message
    assert processor.end_of_requests.is_set()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_unexpected_exception(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue when an unexpected exception occurs."""

    # Mock the post_payload method to raise an unexpected exception
    processor.post_payload = AsyncMock(side_effect=Exception("Unexpected error"))

    # Populate the request queue with a sample request
    sample_request = {"input": "test"}
    await processor.request_queue.put((sample_request, 0))

    mock_session = AsyncMock()

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    # Assert that the failed queue contains the expected error
    failed_item = await processor.failed_queue.get()
    assert failed_item["error"] == "Error: Processing request failed."
    assert processor.end_of_requests.is_set()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_rate_limit_retry(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue when a rate limit exception occurs."""

    mock_response = AsyncMock()
    mock_response.ok = False
    mock_response.status = 429
    mock_response.reason = "Too Many Requests"
    mock_response.headers = {}
    mock_response.json.return_value = {"error": {"message": "Rate limit exceeded"}}

    mock_session = MagicMock()
    mock_session.post.return_value = MockPostContextManager(
        mock_response, {"Content-Type": "application/json"}
    )

    await processor.request_queue.put(({"input": "test"}, 0))

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    assert processor.retry_queue.qsize() == 1
    assert processor.end_of_requests.is_set()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_multiple_successful_requests(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue when multiple successful requests are processed."""

    mock_response = {"result": "success", "data": [{"embedding": "mock_embedding"}]}
    processor.post_payload = AsyncMock(return_value=mock_response)

    sample_requests = [{"input": f"test_{i}"} for i in range(5)]
    for req in sample_requests:
        await processor.request_queue.put((req, 0))

    mock_session = AsyncMock()

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    for index, _ in enumerate(sample_requests):
        result = await processor.result_queue.get()
        assert result == {
            "embedding": "mock_embedding",
            "input": f"test_{index}",
            "model": None,
            "row_id": None,
            "name": None,
            "chunk_id": None,
        }


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_multiple_failed_requests(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue when multiple failed requests are processed."""

    mock_error = CustomClientResponseError(
        status=400, response_data={}, request_info={}, history=""
    )
    processor.post_payload = AsyncMock(side_effect=mock_error)

    error_message = "Test error"
    processor.handle_error_response = AsyncMock(return_value=error_message)

    sample_requests = [{"input": f"test_{i}"} for i in range(5)]
    for req in sample_requests:
        await processor.request_queue.put((req, 0))

    mock_session = AsyncMock()

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    for _ in sample_requests:
        failed_item = await processor.failed_queue.get()
        assert failed_item["error"] == error_message


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer_process_queue_rate_limit_retry_multiple_requests(
    processor: AsyncJSONLProcessor,
):
    """Test consumer_process_queue when a rate limit exception occurs for multiple requests."""

    mock_response = AsyncMock()
    mock_response.ok = False
    mock_response.status = 429
    mock_response.reason = "Too Many Requests"
    mock_response.headers = {}
    mock_response.json.return_value = {"error": {"message": "Rate limit exceeded"}}

    mock_session = MagicMock()
    mock_session.post.return_value = MockPostContextManager(
        mock_response, {"Content-Type": "application/json"}
    )

    sample_requests = [{"input": f"test_{i}"} for i in range(5)]
    for req in sample_requests:
        await processor.request_queue.put((req, 0))

    # Run the consumer_process_queue method for a short duration
    consumer_task = asyncio.create_task(
        processor.consumer_process_queue(
            mock_session, processor.request_queue, processor.end_of_requests
        )
    )
    await asyncio.sleep(0.1)  # Allow some time for the consumer to process items
    processor.end_of_file.set()  # Signal the end of file
    await consumer_task  # Wait for the consumer task to complete

    assert processor.retry_queue.qsize() == len(sample_requests)


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_consumer(processor: AsyncJSONLProcessor):
    """Test the consumer method for processing requests from the request queue."""

    # Mock the post_payload method to return a successful response
    mock_response = {"result": "success", "data": [{"embedding": "mock_embedding"}]}
    processor.post_payload = AsyncMock(return_value=mock_response)

    # Populate the request queue with a sample request
    sample_request = {"input": "test"}
    await processor.request_queue.put((sample_request, 0))

    mock_session = AsyncMock()

    # Run the consumer method for a short duration
    consumer_task = asyncio.create_task(processor.consumer(mock_session))
    await asyncio.sleep(0.1)
    processor.end_of_file.set()
    await consumer_task

    # Assert that the result queue contains the expected response
    result = await processor.result_queue.get()
    assert result == {
        "embedding": "mock_embedding",
        "input": "test",
        "model": None,
        "row_id": None,
        "name": None,
        "chunk_id": None,
    }
    assert processor.end_of_requests.is_set()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_retry_consumer(processor: AsyncJSONLProcessor):
    """Test the retry_consumer method for processing requests from the retry queue."""

    # Mock the post_payload method to return a successful response after a retry
    mock_response = {"result": "success", "data": [{"embedding": "mock_embedding"}]}
    processor.post_payload = AsyncMock(return_value=mock_response)

    # Populate the retry queue with a sample request
    sample_request = {"input": "test_retry"}
    await processor.retry_queue.put((sample_request, 0))

    mock_session = AsyncMock()

    # Start the retry_consumer in a separate task
    retry_consumer_task = asyncio.create_task(processor.retry_consumer(mock_session))

    # Allow some time for the retry_consumer to start processing
    await asyncio.sleep(0.1)

    # Signal that there are no more request to process
    processor.end_of_file.set()

    # Wait for the retry_consumer task to complete
    await retry_consumer_task

    # Assert that the result queue contains the expected response
    result = await processor.result_queue.get()
    assert result == {
        "embedding": "mock_embedding",
        "input": "test_retry",
        "model": None,
        "row_id": None,
        "name": None,
        "chunk_id": None,
    }
    assert processor.retry_queue.empty()
    assert processor.end_of_retries.is_set()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_log_status_logs_at_intervals(processor: AsyncJSONLProcessor):
    """Test if log_status logs at the expected intervals."""

    # Mock the status_tracker's log_status method
    processor.status_tracker.log_status = MagicMock()

    interval = 0.1  # 100 milliseconds for testing purposes

    # Start the log_status in a separate task
    log_status_task = asyncio.create_task(processor.log_status(interval))

    # Allow some time for log_status to log multiple times
    await asyncio.sleep(interval * 3 + 0.05)  # Slightly more than 3 intervals

    # Cancel the log_status task to stop it
    log_status_task.cancel()

    # Assert that the log_status method of the status_tracker was called approximately 3 times
    assert 2 <= processor.status_tracker.log_status.call_count <= 4


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_log_status_continuous_logging(processor: AsyncJSONLProcessor):
    """Test if log_status continues to log indefinitely."""

    # Mock the status_tracker's log_status method
    processor.status_tracker.log_status = MagicMock()

    interval = 0.1  # 100 milliseconds for testing purposes

    # Start the log_status in a separate task
    log_status_task = asyncio.create_task(processor.log_status(interval))

    # Allow some time for log_status to log
    try:
        await asyncio.wait_for(log_status_task, timeout=interval * 2)
    except TimeoutError:
        # Expected behavior, as log_status should run indefinitely
        pass
    finally:
        # Cancel the log_status task to stop it
        log_status_task.cancel()

    # Assert that the log_status method of the status_tracker was called
    assert processor.status_tracker.log_status.call_count > 0


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_run_method(processor: AsyncJSONLProcessor):
    """Test the run method of AsyncJSONLProcessor."""

    # Mock the methods called within run
    processor.reader = AsyncMock()
    processor.consumer = AsyncMock()
    processor.retry_consumer = AsyncMock()
    processor.writer = AsyncMock()
    processor.log_status = AsyncMock()

    # Mock the status_tracker methods
    processor.status_tracker.start_job = MagicMock()
    processor.status_tracker.end_job = MagicMock()
    processor.status_tracker.log_status = MagicMock()

    # Run the method
    await processor.run()

    # Assert that the methods were called
    processor.reader.assert_called_once()
    processor.consumer.assert_called_once()
    processor.retry_consumer.assert_called_once()
    assert processor.writer.call_count == 2
    processor.log_status.assert_called_once()

    # Check the arguments for the writer calls
    first_call_args, second_call_args = processor.writer.call_args_list

    # Check the arguments for the first call
    assert first_call_args[0][1] == processor.output_file
    assert isinstance(first_call_args[0][2], ResponseJSONLSchema)

    # Check the arguments for the second call
    assert second_call_args[0][1] == processor.failed_file
    assert isinstance(second_call_args[0][2], ResponseFailedJSONLSchema)

    # Assert that the job was marked as started and ended
    processor.status_tracker.start_job.assert_called_once()
    processor.status_tracker.end_job.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("config", [{}], indirect=True)
async def test_asyncjsonlprocessor_run_method_with_exceptions(processor: AsyncJSONLProcessor):
    """Test the run method of AsyncJSONLProcessor when an exception is raised."""

    # Mock the methods called within run to raise an exception
    processor.reader = AsyncMock(side_effect=Exception("Test exception"))
    processor.consumer = AsyncMock()
    processor.retry_consumer = AsyncMock()
    processor.writer = AsyncMock()
    processor.log_status = AsyncMock()
    processor.logger = MagicMock()

    # Mock the status_tracker methods
    processor.status_tracker.start_job = MagicMock()
    processor.status_tracker.end_job = MagicMock()
    processor.status_tracker.log_status = MagicMock()

    # Execute
    await processor.run()

    # Verify
    processor.reader.assert_called_once()
    processor.logger.exception.assert_called_with(
        "An error occurred during processing %s", "Test exception"
    )
    processor.status_tracker.start_job.assert_called_once()
    processor.status_tracker.end_job.assert_called_once()
