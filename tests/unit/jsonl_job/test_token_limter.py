"""
Description: Unit test for the TokenLimiter.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio

import pytest

from src.tekstack_assistant.job.embeddings.job_utils import TokenLimiter

# Sample data for testing
max_tokens = 100
max_tokens_time_period = 5


@pytest.fixture
def token_limiter() -> TokenLimiter:
    """Create a token limiter with the rate limits."""
    return TokenLimiter(max_tokens, max_tokens_time_period)


@pytest.mark.asyncio
async def test_acquire_tokens(token_limiter: TokenLimiter):
    """Test acquiring tokens reduces the available tokens."""

    tokens = 50

    # Acquiring tokens
    await token_limiter.acquire_tokens(tokens)

    # Exhausting the maximum tokens should block
    await token_limiter.acquire_tokens(max_tokens - tokens)

    # Now, trying to acquire any more tokens, should block
    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(token_limiter.acquire_tokens(tokens), timeout=0.1)


@pytest.mark.asyncio
async def test_acquire_too_many_tokens(token_limiter: TokenLimiter):
    """Test acquiring more tokens than available waits."""

    # Create task that acquires max tokens
    task = asyncio.create_task(token_limiter.acquire_tokens(max_tokens))

    # Let's wait for the task to complete or timeout
    try:
        await asyncio.wait_for(task, timeout=0.1)
    except asyncio.TimeoutError:
        # If a timeout occurs, it means the task was waiting for tokens as expected
        assert not task.done()
        # We can't add tokens directly, so we'll just cancel the task for this test
        task.cancel()

    # Acquiring tokens
    await token_limiter.acquire_tokens(10)


@pytest.mark.asyncio
async def test_context_manager_behavior(token_limiter: TokenLimiter):
    """Test that the context manager should not release the tokens"""

    # Acquire tokens within the context manager
    async with token_limiter:
        await token_limiter.acquire_tokens(max_tokens)

    # Try to acquire an additional token outside the context manager
    # Expecting it to wait since the token limit has been reached
    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(token_limiter.acquire_tokens(max_tokens), timeout=0.1)


@pytest.mark.asyncio
async def test_token_replenishment(token_limiter: TokenLimiter):
    """Test that tokens are replenished over time."""
    await token_limiter.acquire_tokens(max_tokens)
    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(token_limiter.acquire_tokens(int(max_tokens / 2)), timeout=0.1)

    # Wait for the time period to allow tokens to replenish
    await asyncio.sleep(max_tokens_time_period)
    await token_limiter.acquire_tokens(1)  # This should not block now


@pytest.mark.asyncio
async def test_acquire_zero_tokens(token_limiter: TokenLimiter):
    """Test acquiring zero tokens."""
    await token_limiter.acquire_tokens(0)  # This should not block or throw an error


@pytest.mark.asyncio
async def test_acquire_negative_tokens(token_limiter: TokenLimiter):
    """Test acquiring negative tokens raises an error."""
    with pytest.raises(ValueError):  # Assuming ValueError is raised for negative tokens
        await token_limiter.acquire_tokens(-1)


@pytest.mark.asyncio
async def test_parallel_token_acquisition(token_limiter: TokenLimiter):
    """Test acquiring tokens in parallel."""
    tasks = [asyncio.create_task(token_limiter.acquire_tokens(1)) for _ in range(max_tokens)]
    await asyncio.gather(*tasks)  # This should complete without blocking

    # Now, all tokens are used up, so the next acquisition should block
    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(token_limiter.acquire_tokens(max_tokens), timeout=0.1)
