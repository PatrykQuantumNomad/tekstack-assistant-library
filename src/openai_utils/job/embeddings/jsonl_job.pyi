from .job_config import Config as Config, StatusTracker as StatusTracker
from .job_utils import CustomClientResponseError as CustomClientResponseError, TokenLimiter as TokenLimiter
from .jsonl_job_schema import RequestJSONLSchema as RequestJSONLSchema, ResponseFailedJSONLSchema as ResponseFailedJSONLSchema, ResponseJSONLSchema as ResponseJSONLSchema
from .token_counter import RequestTokenCounter as RequestTokenCounter
from _typeshed import Incomplete
from aiohttp import ClientSession
from asyncio import Event, Queue
from typing import Any, Optional, Union

class AsyncJSONLProcessor:
    request_token_counter: Incomplete
    input_file: Incomplete
    output_file: Incomplete
    failed_file: Incomplete
    request_limiter: Incomplete
    token_limiter: Incomplete
    request_queue: Incomplete
    result_queue: Incomplete
    result_queue_timeout: Incomplete
    failed_queue: Incomplete
    failed_queue_timeout: Incomplete
    retry_queue: Incomplete
    max_retries: Incomplete
    retry_delay: Incomplete
    url: Incomplete
    headers: Incomplete
    logger: Incomplete
    logging_interval: Incomplete
    status_tracker: Incomplete
    end_of_file: Incomplete
    end_of_requests: Incomplete
    end_of_retries: Incomplete
    queue_lock: Incomplete
    writer_lock: Incomplete
    def __init__(self, config: Config) -> None: ...
    async def reader(self, schema: RequestJSONLSchema) -> None: ...
    async def writer(self, queue: Queue[dict[str, Any]], output_file: str, schema: Union[ResponseJSONLSchema, ResponseFailedJSONLSchema]) -> None: ...
    async def post_payload(self, session: ClientSession, payload: dict[str, Any]) -> dict[str, Any]: ...
    async def handle_error_response(self, response_error: CustomClientResponseError, retry_count: int, request_data: dict[str, Any]) -> Optional[str]: ...
    async def consumer_process_queue(self, session: ClientSession, queue: Queue[tuple[dict[str, Any], int]], end_event: Event, retry_delay: Optional[float] = ...) -> None: ...
    async def consumer(self, session: ClientSession) -> None: ...
    async def retry_consumer(self, session: ClientSession) -> None: ...
    async def log_status(self, interval: float) -> None: ...
    async def run(self) -> None: ...
    async def shutdown(self) -> None: ...
