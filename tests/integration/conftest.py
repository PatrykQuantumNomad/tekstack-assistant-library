"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: This module contains setup functions called fixtures that each test will use. 
Pytest automatically discovers these fixtures and injects them into your tests as needed. 
Fixtures have explicit names and are activated by declaring them in your test functions 
as input arguments.
"""
import os
from typing import Generator

import openai
import pytest
from testcontainers.redis import RedisContainer

# import fixtures
from .aio_client_fixtures import (
    mock_server_echo,
    mock_server_rate_limit,
    mock_server_token_rate_limit,
)

ENV_PATH = "tests/integration/.env"


@pytest.fixture(scope="module")
def load_dotenv() -> None:
    """Load environment variables from a .env file."""
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH) as f:
            for line in f:
                if line.strip() == "" or line.startswith("#"):
                    continue
                key, value = line.strip().split("=", 1)
                os.environ[key] = value
    else:
        raise Exception(f"{ENV_PATH} does not exist.")


@pytest.fixture(scope="module")
def set_openai_key(load_dotenv) -> None:
    """Set OpenAI API key using an environment variable."""
    openai.api_key = os.getenv("OPENAI_API_KEY")
    if openai.api_key is None:
        raise Exception("OPENAI_API_KEY is not set in the environment variables.")


@pytest.fixture(scope="module")
def redis_container() -> Generator[RedisContainer, None, None]:
    """Fixture to setup and teardown Redis container"""
    with RedisContainer(image="redis/redis-stack:latest") as get_redis_container:
        yield get_redis_container
