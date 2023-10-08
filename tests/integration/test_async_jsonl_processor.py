"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test for the Async JSONL Processor Job.
"""
import asyncio
import json
import logging
import os
import tempfile
from typing import Awaitable

import pytest
import tiktoken
from aiofile import AIOFile
from aiohttp.test_utils import TestClient
from aioresponses import aioresponses

from src.openai_utils.job.embeddings.job_config import Config
from src.openai_utils.job.embeddings.job_utils import CustomClientResponseError
from src.openai_utils.job.embeddings.jsonl_job import AsyncJSONLProcessor
from src.openai_utils.job.embeddings.jsonl_job_schema import RequestJSONLSchema, ResponseJSONLSchema

# Set up basic logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


@pytest.fixture
def sample_config(load_dotenv) -> Config:
    """Test configuration for the Async JSONL Processor Job."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set.")

    return Config(
        api_key=api_key,
        encoding=tiktoken.get_encoding("cl100k_base"),
        url="https://api.openai.com/v1/embeddings",
        input_file="test_input.jsonl",
        output_file="test_output.jsonl",
        requests_rate_limit_requests=10,
        requests_rate_limit_window=10,
        tokens_rate_limit=1000,
        tokens_rate_limit_window=60,
        request_queue_maxsize=10,
        result_queue_maxsize=10,
        failed_queue_maxsize=10,
        retry_queue_maxsize=10,
        max_retries=2,
        retry_delay=5,
    )


@pytest.mark.asyncio
async def test_reader(sample_config: Config) -> None:
    """Test the reader, reading from a file."""

    schema = RequestJSONLSchema()
    sample_request = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "What is the capital of France?",
        "name": "questions.txt",
        "chunk_id": 1,
    }
    serialized_request = schema.dumps(sample_request)

    with tempfile.TemporaryDirectory() as tmpdir:
        # Construct the full path for the input file within the temporary directory
        input_file_path = os.path.join(tmpdir, sample_config.input_file)

        async with AIOFile(input_file_path, "w") as afp:
            await afp.write(serialized_request + "\n")

        # Update the sample_config input file path based on the setup_input_file fixture
        sample_config.input_file = input_file_path

        processor = AsyncJSONLProcessor(sample_config)

        await processor.reader(RequestJSONLSchema())
        request_data, _ = await processor.request_queue.get()

        assert request_data == {
            "row_id": 1,
            "model": "gpt-3.5-turbo",
            "input": "What is the capital of France?",
            "name": "questions.txt",
            "chunk_id": 1,
        }


@pytest.mark.asyncio
async def test_writer(sample_config: Config) -> None:
    """Test the writer, writing to a file."""

    # Sample response data
    sample_response = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "What is the capital of France?",
        "name": "questions.txt",
        "chunk_id": 1,
        "embedding": [1.0, 2.0],
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        output_file_path = os.path.join(tmpdir, "test_output.jsonl")
        sample_config.output_file = output_file_path

        processor = AsyncJSONLProcessor(sample_config)
        await processor.result_queue.put(sample_response)

        # Start the writer in a separate task
        writer_task = asyncio.create_task(
            processor.writer(processor.result_queue, output_file_path, ResponseJSONLSchema())
        )

        # Wait for the result queue to be empty
        await processor.result_queue.join()

        # Set the end_of_requests event to signal the writer to stop
        processor.end_of_requests.set()

        # Now, wait for the writer task to complete
        await writer_task

        async with AIOFile(output_file_path, "r") as afp:
            content = await afp.read()
            assert content.strip() == json.dumps(sample_response)


@pytest.mark.asyncio
async def test_post_payload(sample_config: Config, mock_server_echo: Awaitable[TestClient]) -> None:
    """
    Test that the post_payload method sends a request to a mock server
    and receives the expected response.
    """

    # Retrieve the test client from the mock server
    client: TestClient = await mock_server_echo

    # Update the sample_config with the mock server's endpoint URL
    sample_config.url = client.make_url("/post").human_repr()

    # Define a sample payload to send to the mock server
    sample_payload = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "What is the capital of France?",
        "name": "questions.txt",
        "chunk_id": 1,
    }

    # Initialize the processor using the provided configuration
    processor = AsyncJSONLProcessor(sample_config)

    # Use the client's session to send the sample payload to the mock server
    response = await processor.post_payload(client.session, sample_payload)

    # Assert that the received response matches the original sample payload
    assert response["json"] == sample_payload


@pytest.mark.asyncio
async def test_post_payload_404_error(
    sample_config: Config, mock_server_echo: Awaitable[TestClient]
) -> None:
    """Test that the post_payload method handles a 404 error appropriately."""

    # Update the sample_config with the mock server's 404 endpoint URL
    client: TestClient = await mock_server_echo
    sample_config.url = client.make_url("/status/404").human_repr()

    # Define a sample payload
    sample_payload = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "What is the capital of France?",
        "name": "questions.txt",
        "chunk_id": 1,
    }

    # Initialize the processor with the updated configuration
    processor = AsyncJSONLProcessor(sample_config)

    # Attempt to post the payload and expect a CustomClientResponseError to be raised
    with pytest.raises(CustomClientResponseError) as exc_info:
        await processor.post_payload(client.session, sample_payload)

    # Assert that the raised exception has the expected 404 status code
    assert exc_info.value.status == 404


@pytest.mark.asyncio
async def test_post_payload_429_error(
    sample_config: Config, mock_server_echo: Awaitable[TestClient]
) -> None:
    """Test that the post_payload method handles a 429 error appropriately."""

    # Update the sample_config with the mock server's 429 endpoint URL
    client: TestClient = await mock_server_echo
    sample_config.url = client.make_url("/status/429").human_repr()

    # Define a sample payload
    sample_payload = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "What is the capital of France?",
        "name": "questions.txt",
        "chunk_id": 1,
    }

    # Initialize the processor with the updated configuration
    processor = AsyncJSONLProcessor(sample_config)

    # Attempt to post the payload and expect a CustomClientResponseError to be raised
    with pytest.raises(CustomClientResponseError) as exc_info:
        await processor.post_payload(client.session, sample_payload)

    # Assert that the raised exception has the expected 429 status code
    assert exc_info.value.status == 429


@pytest.mark.parametrize("rate_limit_config", [{"rate_limit_window": 5, "rate_limit_requests": 1}])
@pytest.mark.asyncio
async def test_post_payload_rate_limit(
    sample_config: Config,
    mock_server_rate_limit: Awaitable[TestClient],
    rate_limit_config: dict[str, float],
) -> None:
    """
    Test the post_payload method to ensure that it adheres to rate limits.

    This test aims to validate that the `post_payload` method correctly respects
    rate limit configurations and avoids making excessive requests that would trigger
    rate-limiting errors.

    Parameters:
    - sample_config: A sample configuration object, to be used for testing.
    - mock_server_rate_limit: A mock server that simulates rate-limiting based on the
        provided rate_limit_config.
    - rate_limit_config: A dictionary containing rate-limit settings (i.e., rate_limit_window and
        rate_limit_requests) to apply during the test.

    Expected Outcome:
    - The post_payload method should correctly handle rate limits and only make a permissible
        number of requests within the specified rate_limit_window.
    """

    # Acquire a TestClient instance connected to the mock rate-limiting server.
    client: TestClient = await mock_server_rate_limit

    # Adjust the sample_config's target URL to the mock server's "/rate-limit" endpoint.
    sample_config.url = client.make_url("/rate-limit").human_repr()

    # Extract the rate limit configuration values from the provided parameter.
    rate_limit_window = rate_limit_config["rate_limit_window"]
    rate_limit_requests = rate_limit_config["rate_limit_requests"]

    # Define how aggressively we want our client to send requests. The larger
    # the aggressiveness_multiplier, the faster rate-limit errors are expected.
    aggressiveness_multiplier = 4.00

    # Calculate the total number of requests that the client will make within the
    # rate_limit_window and in total.
    client_requests_in_window = rate_limit_requests * aggressiveness_multiplier
    total_client_requests = client_requests_in_window + rate_limit_requests

    # Logging various calculated values for debugging purposes.
    logging.debug("Rate limit window: %s", rate_limit_window)
    logging.debug("Rate limit requests: %s", rate_limit_requests)
    logging.debug("Client requests in window: %s", client_requests_in_window)
    logging.debug("Total client requests: %s", total_client_requests)

    # Adjust the sample_config to match our testing parameters.
    sample_config.requests_rate_limit_requests = client_requests_in_window
    sample_config.requests_rate_limit_window = rate_limit_window

    # Define a sample payload that will be sent to the server.
    sample_payload = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "What is the capital of France?",
        "name": "questions.txt",
        "chunk_id": 1,
    }

    # Instantiate a processor to handle payload sending.
    processor = AsyncJSONLProcessor(sample_config)

    errors = 0

    # Simulate sending multiple requests to test the rate-limit handling logic.
    for _ in range(int(total_client_requests)):
        try:
            await processor.post_payload(client.session, sample_payload)
        except CustomClientResponseError as exc:
            if exc.status == 429:  # Rate Limit Exceeded HTTP status code
                errors += 1

    # Check the number of rate-limiting errors and ensure it matches the expected count.

    expected_errors = total_client_requests - rate_limit_requests

    logging.debug("Errors: %s", errors)
    logging.debug("Requests above limit: %s", expected_errors)

    # Assert that the number of rate-limiting errors matches our expected outcome.
    assert (
        errors == expected_errors
    ), f"Expected {expected_errors} rate limit errors, but got {errors}"


@pytest.mark.parametrize("token_limit_config", [{"token_limit": 1000, "token_limit_window": 5}])
@pytest.mark.asyncio
async def test_post_payload_token_rate_limit(
    sample_config: Config,
    mock_server_token_rate_limit: Awaitable[TestClient],
    token_limit_config: dict[str, float],
) -> None:
    """Test that the post_payload method respects the token rate limit."""

    # Set up the client and update the config with the mock server's URL
    client: TestClient = await mock_server_token_rate_limit
    sample_config.url = client.make_url("/token-rate-limit").human_repr()

    # Extract the rate limit configuration values from the provided parameter.
    tokens_limit: float = token_limit_config["token_limit"]
    tokens_limit_window: float = token_limit_config["token_limit_window"]

    # Update the sample_config to match our testing parameters.
    sample_config.tokens_rate_limit = tokens_limit
    sample_config.tokens_rate_limit_window = tokens_limit_window

    # Sample payload
    sample_payload = {
        "row_id": 1,
        "model": "gpt-3.5-turbo",
        "input": "Test input." + "A" * (300 - 63),
    }

    # Create the processor
    processor = AsyncJSONLProcessor(sample_config)

    errors = 0
    requests_sent = 0
    max_requests = 10

    # Keep sending requests until we hit the token rate limit
    while requests_sent < max_requests:
        try:
            await processor.post_payload(client.session, sample_payload)
            requests_sent += 1
        except CustomClientResponseError as exc:
            if exc.status == 429:
                errors += 1

    logging.debug("Requests sent: %s", requests_sent)
    logging.debug("Errors: %s", errors)
    assert errors > 0, f"Expected rate limit errors, but got {errors}"
    assert requests_sent == max_requests


@pytest.mark.asyncio
async def test_full_process(sample_config: Config) -> None:
    """Test that the full_process."""

    # Arrange
    sample_config.input_file = os.path.join(os.path.dirname(__file__), "data", "requests.jsonl")
    result_file_path = os.path.join(os.path.dirname(__file__), "data", "result.jsonl")

    # Delete the previous result.jsonl if it exists
    if os.path.exists(result_file_path):
        os.remove(result_file_path)

    sample_config.output_file = result_file_path

    # Update the sample_config with the real endpoint URL
    processor = AsyncJSONLProcessor(sample_config)

    # Act

    # Run the full process
    await processor.run()

    # Assert
    assert os.path.exists(result_file_path)
    assert os.path.getsize(result_file_path) > 0
    with open(result_file_path, "r", encoding="utf-8") as result_file:
        for line in result_file:
            assert json.loads(line)


@pytest.mark.asyncio
async def test_failed_requests(sample_config: Config) -> None:
    """Test that failed requests are written to the failed file."""

    # Arrange
    sample_config.input_file = os.path.join(
        os.path.dirname(__file__), "data", "invalid_requests.jsonl"
    )
    result_file_path = os.path.join(os.path.dirname(__file__), "data", "result.jsonl")
    failed_file_path = os.path.join(os.path.dirname(__file__), "data", "result.failed.jsonl")

    # Delete the previous result.jsonl if it exists
    if os.path.exists(result_file_path):
        os.remove(result_file_path)

    # Delete the previous failed_results.jsonl if it exists
    if os.path.exists(failed_file_path):
        os.remove(failed_file_path)

    sample_config.output_file = result_file_path

    # Update the sample_config with the real endpoint URL
    processor = AsyncJSONLProcessor(sample_config)

    # Act

    # Run the full process
    await processor.run()

    # Assert
    assert os.path.exists(failed_file_path)
    assert os.path.getsize(failed_file_path) > 0
    with open(failed_file_path, "r", encoding="utf-8") as failed_file:
        for line in failed_file:
            failed_request = json.loads(line)
            assert "error" in failed_request

    sample_config.output_file = result_file_path

    # Update the sample_config with the real endpoint URL
    processor = AsyncJSONLProcessor(sample_config)

    # Act

    # Run the full process
    await processor.run()

    # Assert
    assert os.path.exists(failed_file_path)
    assert os.path.getsize(failed_file_path) > 0
    with open(failed_file_path, "r", encoding="utf-8") as failed_file:
        for line in failed_file:
            failed_request = json.loads(line)
            assert "error" in failed_request


@pytest.mark.asyncio
async def test_rate_limit_responses_handling(sample_config: Config) -> None:
    """Test that rate limits responses are handled correctly."""

    # Arrange
    sample_config.input_file = os.path.join(os.path.dirname(__file__), "data", "requests.jsonl")
    result_file_path = os.path.join(os.path.dirname(__file__), "data", "result.jsonl")
    failed_file_path = os.path.join(os.path.dirname(__file__), "data", "result.failed.jsonl")

    # Delete the previous result.jsonl if it exists
    if os.path.exists(result_file_path):
        os.remove(result_file_path)

    # Delete the previous failed_results.jsonl if it exists
    if os.path.exists(failed_file_path):
        os.remove(failed_file_path)

    sample_config.output_file = result_file_path

    sample_config.result_queue_timeout = 0.5
    sample_config.failed_queue_timeout = 0.5
    sample_config.max_retries = 1
    sample_config.retry_delay = 0.1
    sample_config.logging_interval = 1

    # Mock the server's response to simulate a rate limit error
    rate_limit_response = {
        "error": {"code": 429, "message": "Rate limit exceeded", "type": "rate_limit_error"}
    }

    with aioresponses() as mocked:
        mocked.post(sample_config.url, status=429, payload=rate_limit_response, repeat=True)

        # Create the processor and run it
        processor = AsyncJSONLProcessor(sample_config)
        await processor.run()

    # Assert
    # Ensure that the failed file exists and has content
    assert os.path.exists(failed_file_path)
    assert os.path.getsize(failed_file_path) > 0

    # Check the contents of the failed file
    with open(failed_file_path, "r", encoding="utf-8") as failed_file:
        for line in failed_file:
            failed_request = json.loads(line)
            assert "error" in failed_request
            assert failed_request["error"] == (
                "Error: Rate limit retries reached. Status: 429, data: "
                "{'error': {'code': 429, 'message': 'Rate limit exceeded', "
                "'type': 'rate_limit_error'}}"
            )
