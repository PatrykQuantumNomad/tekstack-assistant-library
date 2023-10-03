"""
AsyncJSONLProcessor Module
---------------------------

Description:
This module provides an asynchronous ETL (Extract, Transform, Load) process for handling
JSONL (JSON Lines) files. The primary functionality is to read requests from an input JSONL
file, send them to a specified URL, and write the responses to an output JSONL file.
Failed requests are retried a specified number of times before being written
to a separate failed JSONL file.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio
import json
import logging
from asyncio import Event, Lock, Queue, TimeoutError
from typing import Any, Optional, Union

from aiofile import async_open
from aiohttp import ClientSession
from aiolimiter import AsyncLimiter
from marshmallow.exceptions import ValidationError

from .job_config import Config, StatusTracker
from .job_utils import CustomClientResponseError, TokenLimiter
from .jsonl_job_schema import RequestJSONLSchema, ResponseFailedJSONLSchema, ResponseJSONLSchema
from .token_counter import RequestTokenCounter


class AsyncJSONLProcessor:
    """A class used to asynchronously process JSONL files.

    This class reads requests from an input JSONL file, sends them to a specified URL, and writes
    the responses to an output JSONL file. If a request fails, it is retried a specified number
    of times before being written to a failed JSONL file. The class uses asyncio and aiohttp to
    process the requests and responses asynchronously.
    """

    def __init__(self, config: Config):
        """Initialize the AsyncJSONLProcessor with the given configuration.

        This method initializes the AsyncJSONLProcessor with the given configuration.
        It sets up the request and response queues, the request and token limiters,
        and the logger.

        Args:
            config (Config): The configuration for the AsyncJSONLProcessor.

        Raises:
            ValueError: If the input or output file is not a JSONL file.
        """
        # Initialize the token counter with the given encoding.
        self.request_token_counter = RequestTokenCounter(config.encoding)

        # set files
        self.input_file = config.input_file
        self.output_file = config.output_file
        self.failed_file = config.failed_file

        # Initialize the request and token limiters with the given rates.
        self.request_limiter = AsyncLimiter(
            config.requests_rate_limit_requests, config.requests_rate_limit_window
        )
        self.token_limiter = TokenLimiter(config.tokens_rate_limit, config.tokens_rate_limit_window)

        # Initialize the request, result, failed, and retry queues with the given max sizes.
        self.request_queue: Queue[tuple[dict[str, Any], int]] = Queue(
            maxsize=config.request_queue_maxsize
        )
        self.result_queue: Queue[dict[str, Any]] = Queue(maxsize=config.result_queue_maxsize)
        self.result_queue_timeout = config.result_queue_timeout
        self.failed_queue: Queue[dict[str, Any]] = Queue(maxsize=config.failed_queue_maxsize)
        self.failed_queue_timeout = config.failed_queue_timeout
        self.retry_queue: Queue[tuple[dict[str, Any], int]] = Queue(
            maxsize=config.retry_queue_maxsize
        )

        # Set the max retries and retry delay.
        self.max_retries = config.max_retries
        self.retry_delay = config.retry_delay

        # Set the URL and headers for the HTTP requests.
        self.url = config.url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config.api_key}",
        }

        # Set the logger. If no logger is provided in the configuration, create a new one.
        if config.logger is None:
            self.logger = logging.getLogger(__name__)
            self.logger.setLevel(logging.INFO)
        else:
            self.logger = config.logger
        self.logging_interval = config.logging_interval

        # Create the status tracker.
        self.status_tracker = StatusTracker()

        # Initialize the events
        self.end_of_file = Event()
        self.end_of_requests = Event()
        self.end_of_retries = Event()

        # Initialize the lock for the request and result queues.
        self.queue_lock = Lock()

        # Initialize the writer lock.
        self.writer_lock = Lock()

    async def reader(self, schema: RequestJSONLSchema) -> None:
        """Read requests from the input JSONL file and put them in the request queue.

        This method reads each line from the input JSONL file, deserializes it into a Python
        dictionary using the RequestJSONLSchema, and puts it in the request queue. The method
        is asynchronous and uses aiofile for non-blocking file I/O.

        Args:
            schema (RequestJSONLSchema): The marshmallow schema to use for deserialization.

        Raises:
            marshmallow.exceptions.ValidationError: If a line in the input file does not
                match the RequestJSONLSchema.
        """
        # Open the input file for reading.
        async with async_open(self.input_file, "r") as afp:
            # Read each line from the file asynchronously.
            async for line in afp:
                try:
                    # Deserialize the line into a Python dictionary using the RequestJSONLSchema.
                    # If the line does not match the schema, a ValidationError is raised.
                    request_data: dict[str, Any] = schema.load(  # type: ignore
                        json.loads(line.strip()), many=False
                    )
                    # Put the request data in the request queue.
                    await self.request_queue.put((request_data, 0))
                except (json.JSONDecodeError, ValidationError) as exc:
                    self.logger.exception("Error processing line: %s. Error: %s", line, str(exc))

                    # Deserialize the line into a Python dictionary without validation
                    # to retrieve the original item and add the error message.
                    try:
                        item = json.loads(line.strip())
                    except json.JSONDecodeError:
                        item = {
                            "row_id": 1,
                            "model": "",
                            "input": "",
                            "name": "",
                            "chunk_id": 1,
                            "error": f"Validation errors: {str(exc)}",
                        }

                    # Put the item with the error message into the failed_queue
                    await self.failed_queue.put(item)

        # Set the end_of_file event when done
        self.end_of_file.set()

    async def writer(
        self,
        queue: Queue[dict[str, Any]],
        output_file: str,
        schema: Union[ResponseJSONLSchema, ResponseFailedJSONLSchema],
    ) -> None:
        """
        Write responses or failed requests from the given queue to the specified JSONL file.

        This method gets each item from the provided queue, serializes it into a JSON string
        using the given schema, and writes it to the specified JSONL file. The method is
        asynchronous and uses aiofile for non-blocking file I/O.

        Args:
            queue (Queue[dict[str, Any]]): The queue from which to get items.
            output_file (str): The name of the JSONL file to write to.
            schema (Union[ResponseJSONLSchema, ResponseFailedJSONLSchema]): The marshmallow schema
                to use for serialization.

        Raises:
            marshmallow.exceptions.ValidationError: If an item in the queue does not
                match the provided schema.
        """
        # Set a timeout based on the queue type
        time_out: float = (
            self.failed_queue_timeout if queue == self.failed_queue else self.result_queue_timeout
        )

        while True:
            try:
                # Try to get an item from the queue with a timeout
                item = await asyncio.wait_for(queue.get(), timeout=time_out)

                # Validate the data
                errors = schema.validate(item)
                if errors:
                    self.logger.error("Validation failed for item %s. Errors: %s", item, errors)
                    # If we're processing the result queue,
                    # add the invalid data to the failed queue
                    if queue != self.failed_queue:
                        item["error"] = f"Validation errors: {errors}"
                        await self.failed_queue.put(item)
                else:
                    json_string = schema.dumps(item)  # type: ignore

                    async with async_open(output_file, "a+") as afp:  # Open in append+read mode
                        await afp.write(json_string + "\n")

                queue.task_done()
            except TimeoutError:
                queue_name = "failed queue" if queue == self.failed_queue else "result queue"
                self.logger.info(
                    "No data in %s for %s seconds. Continuing...", queue_name, time_out
                )
                if queue.empty() and (
                    self.end_of_requests.is_set()
                    if queue == self.result_queue
                    else self.end_of_retries.is_set()
                ):
                    break
            except Exception as exc:
                self.logger.exception("Error in unified_writer: %s", str(exc))

    async def post_payload(self, session: ClientSession, payload: dict[str, Any]) -> dict[str, Any]:
        """Send a POST request with the given payload and return the response.

        This method sends a POST request to the URL specified in the configuration with the given
        payload. It uses the headers specified in the configuration. The method is asynchronous and
        uses aiohttp for non-blocking HTTP requests.

        Args:
            session (ClientSession): The aiohttp client session to use for the request.
            payload (dict[str, Any]): The payload to send in the request.

        Returns:
            dict[str, Any]: The response from the server.

        Raises:
            CustomClientResponseError: If the server returns a non-OK status code.
            Exception: If an error occurs while processing the response.
        """
        try:
            # Count the number of tokens in the payload.
            num_tokens = self.request_token_counter.count_embeddings_request_tokens(payload)
            # Acquire the necessary number of tokens.
            await self.token_limiter.acquire_tokens(num_tokens)
        except Exception as exc:
            self.logger.error("Error counting tokens: %s", str(exc))
            raise exc

        # Acquire a request slot from the request limiter.
        async with self.request_limiter:
            # Send the POST request.
            async with session.post(self.url, json=payload, headers=self.headers) as response:
                # If the response is OK, return the response data.
                if response.ok:
                    json_response = await response.json()
                    self.status_tracker.log_successful_request()
                    return json_response
                else:
                    # Check the content of the response, process it if it is JSON.
                    if "application/json" in response.headers.get("Content-Type", ""):
                        response_data = await response.json()
                    else:
                        response_data = await response.text()

                    # Release the response to free up resources.
                    await response.release()

                    # Raise a CustomClientResponseError with the response data.
                    raise CustomClientResponseError(
                        request_info=response.request_info,
                        history=response.history,
                        status=response.status,
                        message=response.reason,
                        headers=response.headers,
                        response_data=response_data,
                    )

    async def handle_error_response(
        self,
        response_error: CustomClientResponseError,
        retry_count: int,
        request_data: dict[str, Any],
    ) -> Optional[str]:
        """Handle an error response from the server.

        This method logs the error and, if the error is a rate limit error and the maximum number
        of retries has not been reached, puts the request back in the retry queue. Otherwise,
        it returns an error message.

        Args:
            response_error (CustomClientResponseError): The error response from the server.
            retry_count (int): The number of times the request has been retried.
            request_data (dict[str, Any]): The original request data.

        Returns:
            Optional[str]: An error message, if the error is not recoverable; otherwise, None.
        """
        # Get the status code and response data from the error.
        status = response_error.status
        data = response_error.response_data

        # Log the error.
        self.logger.exception("Error occurred for status %s, data: %s", status, data)

        # Try to get the error data from the response data.
        try:
            error_data: dict[str, Any] = data["error"]  # type: ignore
        except (KeyError, TypeError):
            # If the 'error' key is not found in the response data, log the error
            # and return an error message.
            self.logger.exception("'error' not found in response body.")
            return f"Error: 'error' not found in response body. Status: {status}, data: {data}"

        self.logger.info(
            (
                "OpenAI API error received, Error code: %s, Error type: %s, "
                "Error message: %s, Error param: %s"
            ),
            error_data.get("code"),
            error_data.get("type"),
            error_data.get("message"),
            error_data.get("param"),
        )

        # If the status code is 429 (Too Many Requests), handle the rate limit error.
        if status == 429:
            self.logger.exception("429 error occurred: %s", error_data)

            # If the error message indicates a rate limit error and the maximum
            # number of retries has not been reached,
            # put the request back in the retry queue.
            if "Rate limit" in error_data.get("message", ""):
                if retry_count < self.max_retries:
                    self.status_tracker.log_retried_request()
                    await self.retry_queue.put((request_data, retry_count + 1))
                    return None
                else:
                    # If the maximum number of retries has been reached,
                    # return an error message.
                    return f"Error: Rate limit retries reached. Status: {status}, data: {data}"
            else:
                # If the error message does not indicate a rate limit error,
                # return an error message.
                return f"Error: Rate limit. Status: {status}, data: {data}"
        else:
            # If the status code is not 429, return an error message.
            return f"Error: Non-recoverable. Status: {status}, data: {data}"

    async def consumer_process_queue(
        self,
        session: ClientSession,
        queue: Queue[tuple[dict[str, Any], int]],
        end_event: Event,
        retry_delay: Optional[float] = None,
    ) -> None:
        """Processes requests from a given queue.

        Args:
            session (ClientSession): The aiohttp client session to use for the requests.
            queue (Queue[tuple[dict[str, Any], int]]): The queue from which to get requests.
            end_event (Event): Event to set when processing is done.
            retry_delay (Optional[float]): Delay before retrying a request, if applicable.

        Raises:
            CustomClientResponseError: If a custom client response error occurs.
            Exception: If an unexpected error occurs during request processing.
        """

        while True:
            async with self.queue_lock:
                if queue.empty() and self.end_of_file.is_set():
                    break
            try:
                # Try to get a request and its retry count from the queue with a timeout
                request_data, retry_count = await asyncio.wait_for(queue.get(), timeout=5.0)

                # Initialize the error message to None.
                error: Optional[str] = None

                # Increment the counter when processing starts
                self.status_tracker.increment_requests()

                # If the retry delay, sleep for the retry delay.
                # Back off a bit to avoid rate limits.
                if retry_delay:
                    await asyncio.sleep(retry_delay)

                try:
                    # Send the request and get the response.
                    result = await self.post_payload(session, request_data)

                    data: list[dict[str, Any]] = result.get("data", [])  # type: ignore

                    result_processed: dict[str, Any] = {
                        "row_id": request_data.get("row_id"),
                        "model": request_data.get("model"),
                        "input": request_data.get("input"),
                        "name": request_data.get("name"),
                        "chunk_id": request_data.get("chunk_id"),
                        "embedding": data[0]["embedding"],
                    }

                    # Put the response in the result queue.
                    await self.result_queue.put(result_processed)
                except CustomClientResponseError as response_error:
                    # If a CustomClientResponseError occurs,
                    # handle the error and get the error message.
                    error = await self.handle_error_response(
                        response_error, retry_count, request_data
                    )
                except Exception:
                    # If an unexpected error occurs,
                    # log the error and set the error message.
                    self.logger.exception("Error occurred processing request.")
                    error = "Error: Processing request failed."

                # If an error occurred, put the request and error message in the failed queue.
                if error is not None:
                    request_data["error"] = error
                    self.status_tracker.log_failed_request()
                    await self.failed_queue.put(request_data)

                # Decrement the counter when processing ends
                self.status_tracker.decrement_requests()

                # Mark the task as done to allow the queue to track progress.
                queue.task_done()
            except TimeoutError:
                continue

        end_event.set()

    async def consumer(self, session: ClientSession) -> None:
        """Processes requests from the request queue and puts the responses in the result queue.

        Args:
            session (ClientSession): The aiohttp client session to use for the requests.
        """
        await self.consumer_process_queue(session, self.request_queue, self.end_of_requests)

    async def retry_consumer(self, session: ClientSession) -> None:
        """Processes requests from the retry queue and puts the responses in the result queue.

        Args:
            session (ClientSession): The aiohttp client session to use for the requests.
        """
        await self.consumer_process_queue(
            session, self.retry_queue, self.end_of_retries, self.retry_delay
        )

    async def log_status(self, interval: float) -> None:
        """Log the status of the process every `interval` seconds."""
        while True:
            self.status_tracker.log_status(self.logger)
            await asyncio.sleep(interval)

    async def run(self):
        """Run the AsyncJSONLProcessor.

        This method starts the reader, consumer, retry_consumer, writer, and writer_failed tasks,
        and waits for them to complete. The method is asynchronous and uses aiohttp for
        non-blocking HTTP requests.

        Raises:
            Exception: If an error occurs while running the tasks.
        """
        try:
            # Mark the start of the job
            self.status_tracker.start_job()

            # Start the log_status task
            log_status_task = asyncio.create_task(self.log_status(self.logging_interval))

            # Create a new aiohttp client session.
            async with ClientSession() as session:
                # Start the reader task.
                reader_task = asyncio.create_task(self.reader(RequestJSONLSchema()))
                # Start the consumer task with the client session.
                consumer_task = asyncio.create_task(self.consumer(session))
                # Start the retry_consumer task with the client session.
                retry_consumer_task = asyncio.create_task(self.retry_consumer(session))
                # Start the writer task.
                writer_task = asyncio.create_task(
                    self.writer(self.result_queue, self.output_file, ResponseJSONLSchema())
                )
                # Start the writer_failed task.
                writer_failed_task = asyncio.create_task(
                    self.writer(self.failed_queue, self.failed_file, ResponseFailedJSONLSchema())
                )

                # Wait for the reader task to complete.
                await reader_task
                # Wait for all tasks in the request queue to complete.
                await self.request_queue.join()
                # Wait for all tasks in the retry queue to complete.
                await self.retry_queue.join()
                # Wait for all tasks in the result queue to complete.
                await self.result_queue.join()

                # Wait for the consumer, retry_consumer, writer, and writer_failed tasks to complete.
                await asyncio.gather(
                    consumer_task,
                    retry_consumer_task,
                    writer_task,
                    writer_failed_task,
                    return_exceptions=True,
                )

                log_status_task.cancel()
                try:
                    await log_status_task
                except asyncio.CancelledError:
                    pass
        except Exception as exc:
            self.logger.exception("An error occurred during processing %s", str(exc))
        finally:
            # Mark the end of the job
            self.status_tracker.end_job()
            # Print the status of the job
            self.status_tracker.log_status(self.logger)

    async def shutdown(self):
        """Gracefully shut down the AsyncJSONLProcessor."""
        self.logger.info("Initiating graceful shutdown...")
        self.end_of_file.set()
        self.end_of_requests.set()
        self.end_of_retries.set()
        await self.request_queue.join()
        await self.retry_queue.join()
        await self.result_queue.join()
        self.logger.info("Shutdown complete.")
