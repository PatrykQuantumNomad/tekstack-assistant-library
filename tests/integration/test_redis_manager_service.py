"""
Integration Tests for AsyncJSONRedisDAO using a local Redis container.

This module contains integration tests for the AsyncJSONRedisDAO class. 
It uses the testcontainers library to spin up a local Redis instance
inside a Docker container.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio
from typing import Any, AsyncGenerator, Callable, Coroutine, List

import pytest
import pytest_asyncio
from pytest import FixtureRequest
from testcontainers.redis import RedisContainer

from src.tekstack_assistant.dao.redis_dao_factory_async import AsyncRedisDAOFactory
from src.tekstack_assistant.dao.redis_dao_json_async import AsyncJSONRedisDAO
from src.tekstack_assistant.model.conversation import Conversation, ConversationConfig
from src.tekstack_assistant.model.message import Message
from src.tekstack_assistant.service.redis_manager_service import RedisManagerService

# The type for a function that, when awaited, produces an AsyncJSONRedisDAO
DAOFactory = Callable[[], Coroutine[None, None, AsyncJSONRedisDAO]]


@pytest_asyncio.fixture(scope="function")
async def create_redis(
    request: FixtureRequest, redis_container: RedisContainer
) -> AsyncGenerator[DAOFactory, None]:
    """Fixture to provide AsyncSearchRedisDAO object."""

    teardown_clients: List[Callable[[], Coroutine[Any, Any, None]]] = []

    async def dao_factory() -> AsyncJSONRedisDAO:
        # Generate a unique index name based on the test function's name
        search_index_name = f"index_async_{request.node.name}"

        # Connection configuration
        host: str = redis_container.get_container_host_ip()
        port: int = int(redis_container.get_exposed_port(6379))
        db: int = 0
        password: str = None  # Assuming no password for the test container
        max_connections: int = 10  # Arbitrary number, adjust as needed

        # Create the DAO
        dao = AsyncRedisDAOFactory.create_redis_dao(
            dao_type="json",
            host=host,
            port=port,
            db=db,
            password=password,
            max_connections=max_connections,
        )

        # Assert that the returned DAO is indeed a AsyncJSONRedisDAO
        assert isinstance(dao, AsyncJSONRedisDAO), "Expected a AsyncJSONRedisDAO instance"

        async def teardown() -> None:
            await dao.client.aclose(close_connection_pool=True)

        teardown_clients.append(teardown)
        return dao

    yield dao_factory

    for teardown in teardown_clients:
        await teardown()


@pytest_asyncio.fixture(scope="function")
async def json_redis_dao(create_redis: DAOFactory) -> AsyncJSONRedisDAO:
    """Fixture to provide AsyncJSONRedisDAO object."""
    return await create_redis()


@pytest.mark.asyncio
async def test_json_redis_set_get(json_redis_dao: AsyncJSONRedisDAO):
    """Test processing a conversation that doesn't already exist in Redis."""

    event_body = {
        "token": "blah",
        "team_id": "T0ED4M2TH",
        "api_app_id": "A111",
        "event": {
            "client_msg_id": "blah",
            "type": "app_mention",
            "text": "<@U05K0LY7A9F> tell me a joke",
            "user": "U0ECZ07S8",
            "ts": "1697980648.709979",
            "blocks": [
                {
                    "type": "rich_text",
                    "block_id": "sAkq0",
                    "elements": [
                        {
                            "type": "rich_text_section",
                            "elements": [
                                {"type": "user", "user_id": "U05K0LY7A9F"},
                                {"type": "text", "text": " tell me a joke"},
                            ],
                        }
                    ],
                }
            ],
            "team": "T0ED4M2TH",
            "channel": "C05F843AUTW",
            "event_ts": "1697980648.709979",
        },
        "type": "event_callback",
        "event_id": "Ev062XJ53SPJ",
        "event_time": 1697980648,
        "authorizations": [
            {
                "enterprise_id": None,
                "team_id": "T0ED4M2TH",
                "user_id": "U05K0LY7A9F",
                "is_bot": True,
                "is_enterprise_install": False,
            }
        ],
        "is_ext_shared_channel": False,
        "event_context": "blah",
    }

    prompt1 = "<Bot> tell me a joke"
    prompt2 = "<Bot> tell me another joke"
    system_prompt = "Sample system prompt"

    conversation = await RedisManagerService.process_conversation(
        json_redis_dao, event_body, prompt1, system_prompt
    )

    assert isinstance(conversation, Conversation)
    assert len(conversation.history) == 2
    assert conversation.history[-1].content == prompt1

    conversation = await RedisManagerService.process_conversation(
        json_redis_dao, event_body, prompt2, system_prompt
    )

    assert isinstance(conversation, Conversation)
    assert len(conversation.history) == 3
    assert conversation.history[-1].content == prompt2
