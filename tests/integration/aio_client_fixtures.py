"""
Mock Server Fixtures for Testing

This module provides mock server fixtures for pytest that simulates various server behaviors,
including echoing POST data and rate-limiting incoming POST requests. These fixtures can be
utilized for testing client-side HTTP logic in an isolated manner without needing to deploy or
interact with a real server.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import logging
import time
from collections import defaultdict
from typing import Awaitable, Callable, DefaultDict

import pytest
import pytest_asyncio
from aiohttp import web
from aiohttp.test_utils import TestClient
from aiohttp.web_app import Application

# Set up basic logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


@pytest_asyncio.fixture
async def mock_server_echo(
    aiohttp_client: Callable[[Application], Awaitable[TestClient]]
) -> TestClient:
    """
    Create an aiohttp TestClient instance with an endpoint that echoes POST data.

    This fixture utilizes the pytest-aiohttp's `aiohttp_client` to create a TestClient.
    This TestClient can be used to simulate HTTP requests against an app instance
    without starting an actual server.

    The created app has a single route, "/post", that echoes back the JSON payload
    of a POST request as a JSON response.

    Args:
    - aiohttp_client: A factory to create a TestClient instance.

    Returns:
    - An instance of TestClient for the created app.
    """

    async def handle_post(request: web.Request) -> web.Response:
        """
        Handle POST requests by echoing back the received JSON data.

        Args:
        - request: Incoming POST request.

        Returns:
        - A JSON response containing the received payload.
        """
        data = await request.json()
        return web.json_response({"json": data})

    async def handle_404(request: web.Request) -> web.Response:
        """
        Handle a POST request and return a 404 status code.

        This async function simulates the behavior of a server endpoint that
        cannot find the requested resource. When invoked, it immediately returns
        a response with a 404 'Not Found' status code.

        Args:
        - request: The incoming request instance provided by the aiohttp framework.

        Returns:
        - web.Response: A response object with a 404 status code.
        """
        return web.Response(status=404)

    async def handle_429(request: web.Request) -> web.Response:
        """
        Handle a POST request and return a 429 status code.

        This async function simulates the behavior of a server endpoint that's
        rate-limiting incoming requests. When invoked, it immediately returns a
        response with a 429 'Too Many Requests' status code.

        Args:
        - request: The incoming request instance provided by the aiohttp framework.

        Returns:
        - web.Response: A response object with a 429 status code.
        """
        return web.Response(status=429)

    app = web.Application()
    app.router.add_post("/post", handle_post)
    app.router.add_post("/status/404", handle_404)
    app.router.add_post("/status/429", handle_429)

    return await aiohttp_client(app)


@pytest_asyncio.fixture
async def mock_server_rate_limit(
    aiohttp_client: Callable[[Application], Awaitable[TestClient]],
    rate_limit_config: dict[str, float],
) -> TestClient:
    """
    Mock server fixture that simulates rate limiting for incoming POST requests.

    This server limits incoming POST requests based on the provided rate limit configuration.
    By default, it allows 10 requests within a 60-second window per IP.
    When this limit is exceeded, the server returns a 429 (Too Many Requests) response.
    Otherwise, a 200 (OK) response with a JSON body {"status": "OK"} is returned.

    Parameters:
    - aiohttp_client: A callable that takes an AIOHTTP web application and returns
        a TestClient instance.
    - rate_limit_config: Dictionary with 'rate_limit_window' and 'rate_limit_requests'
        that dictates the rate limiting behavior of the mock server.

    Returns:
    - TestClient: An AIOHTTP TestClient instance for testing HTTP client logic against
        the mock server.
    """

    # A dictionary to store timestamps of when each IP made requests.
    # This helps in determining if a particular IP exceeded the rate limit.
    request_timestamps: DefaultDict[str, list[float]] = defaultdict(list)

    # Extract rate limiting configuration from the passed dictionary
    # or use the default values.
    rate_limit_window = rate_limit_config.get("rate_limit_window", 60)
    rate_limit_requests = rate_limit_config.get("rate_limit_requests", 10)

    async def handle_rate_limit(request: web.Request) -> web.Response:
        """
        Async handler for incoming requests. Determines whether to allow the request
        or rate-limit it based on the request's originating IP and timestamp.
        """

        # Capture the client's IP. Use a default value if it's not available.
        client_ip: str = request.remote or "default_ip"
        now = time.time()

        # Filter out timestamps that are older than the specified rate_limit_window.
        # This helps in only considering recent requests while checking the rate limit.
        request_timestamps[client_ip] = [
            t for t in request_timestamps[client_ip] if now - t < rate_limit_window
        ]

        # If the current number of recent requests exceeds the allowed limit,
        # respond with a rate limit error.
        if len(request_timestamps[client_ip]) >= rate_limit_requests:
            logger.warning("Rate limit exceeded for IP %s. Returning 429.", client_ip)
            return web.Response(status=429)

        # If the request is within limits, log the request timestamp and
        # respond with a success status.
        request_timestamps[client_ip].append(now)
        logger.info("Allowed request for IP %s.", client_ip)
        return web.json_response({"status": "OK"})

    # Create a mock web application and route POST requests to our handler.
    app = web.Application()
    app.router.add_post("/rate-limit", handle_rate_limit)

    return await aiohttp_client(app)


@pytest_asyncio.fixture
async def mock_server_token_rate_limit(
    aiohttp_client: Callable[[Application], Awaitable[TestClient]],
    token_limit_config: dict[str, float],
) -> TestClient:
    """Create a mock server that enforces token rate limits."""

    consumed_tokens: DefaultDict[float, int] = defaultdict(int)  # {timestamp: tokens_consumed}

    token_limit = token_limit_config.get("token_limit", 100)
    token_limit_window = token_limit_config.get("token_limit_window", 60)

    async def handle_token_rate_limit(request: web.Request) -> web.Response:
        current_time = time.time()

        # Simulate counting tokens based on the request length (or other logic)
        incoming_tokens = len(await request.text())

        logger.debug("Incoming tokens: %s, Consumed tokens: %s", incoming_tokens, consumed_tokens)

        # Remove tokens consumed outside the rate window
        expired = [ts for ts in consumed_tokens if current_time - ts > token_limit_window]
        for ts in expired:
            del consumed_tokens[ts]

        # Check if we would exceed our token rate limit by consuming the incoming tokens
        if sum(consumed_tokens.values()) + incoming_tokens > token_limit:
            return web.json_response({"error": "Token rate limit exceeded"}, status=429)

        # Log the consumed tokens
        consumed_tokens[current_time] += incoming_tokens
        return web.json_response({"status": "OK"})

    app = web.Application()
    app.router.add_post("/token-rate-limit", handle_token_rate_limit)

    return await aiohttp_client(app)
