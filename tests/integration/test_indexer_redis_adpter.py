"""
Integration Tests for Redis Adapter

This test suite ensures the functionality of the Redis adapter's operations including
index creation, vector addition, and vector searches within the Redis index.
It specifically tests:
- Creation of a Redis index using the SearchRedisDAO.
- Adding vectors to the index.
- Searching for the vectors and verifying the returned results.

The tests make use of the `testcontainers` library to run a Redis instance within a
Docker container. This ensures a clean, isolated environment for each test run.

The vectors used in the tests are loaded from a JSON file containing sample embeddings
and associated metadata.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
import os
from typing import Any, Dict, List

import numpy as np
import pytest
import pytest_asyncio
from pytest import FixtureRequest
from redis.commands.search.query import Query
from testcontainers.redis import RedisContainer

from src.tekstack_assistant.dao.redis_dao_factory_async import AsyncRedisDAOFactory
from src.tekstack_assistant.dao.redis_dao_search_async import AsyncSearchRedisDAO
from src.tekstack_assistant.job.indexer.vector.redis_adapter import RedisAdapter
from src.tekstack_assistant.model.index import Vector


@pytest_asyncio.fixture(scope="function")
def search_redis_dao(
    request: FixtureRequest, redis_container: RedisContainer
) -> AsyncSearchRedisDAO:
    """Fixture to provide AsyncSearchRedisDAO object."""

    # Generate a unique index name based on the test function's name
    search_index_name = f"index_{request.node.name}"

    # Connection configuration
    host = redis_container.get_container_host_ip()
    port: int = int(redis_container.get_exposed_port(6379))
    db = 0
    password = None  # Assuming no password for the test container
    max_connections = 10  # Arbitrary number, adjust as needed

    # Create the DAO
    dao = AsyncRedisDAOFactory.create_redis_dao(
        dao_type="search",
        host=host,
        port=port,
        db=db,
        password=password,
        max_connections=max_connections,
        search_index_name=search_index_name,
        decode_responses=False,
    )

    # Assert that the returned DAO is indeed a SearchRedisDAO
    assert isinstance(dao, AsyncSearchRedisDAO), "Expected a SearchRedisDAO instance"

    return dao


@pytest.mark.asyncio
@pytest.mark.usefixtures("search_redis_dao")
async def test_search_redis_add_index(search_redis_dao: AsyncSearchRedisDAO):
    """Test to add vectors to the search index."""

    # Given
    redis_adapter = RedisAdapter(search_redis_dao)
    # setup the and create the index
    await redis_adapter.setup()

    # sample data
    vectors: List[Vector] = []

    # read embedding vectors from the test data file
    output_file = os.path.join(os.path.dirname(__file__), "data", "hello_world.json")

    with open(output_file, "r", encoding="utf-8") as jsonl_file:
        json_data = json.load(jsonl_file)

    text: Dict[str, str] = {"1": "Hello World!", "2": "Goodbye World!"}

    for index, json_object in enumerate(json_data):
        vector = Vector(
            index_id=str(index),
            embedding=json_object["embedding"],
            metadata={
                "model": "text-embedding-ada-002",
                "input": text[str(index + 1)],
                "name": "questions.txt",
                "chunk_id": 0,
            },
        )
        vectors.append(vector)

    # When
    await redis_adapter.add_vectors(vectors)

    # Then

    # Verify if the index has been created
    indices = await search_redis_dao.list_indexes()

    # Use the search_index_name attribute of the search_redis_dao to get the index name
    assert search_redis_dao.search_index_name.encode() in indices

    # Verify if the records have been added to the index
    result: Dict[bytes, Any] = await search_redis_dao.index_search("*")

    assert result["total_results".encode()] == 2

    results: List[Dict[bytes, Any]] = result["results".encode()]
    extra_attributes: Dict[bytes, Any] = results[0]["extra_attributes".encode()]

    assert extra_attributes["model".encode()] == "text-embedding-ada-002".encode()

    # Query the vector
    query = Query(f"*=>[KNN 1 @{RedisAdapter.VECTOR_FIELD_NAME} $vec as score]")

    query_params = {"vec": np.array(vectors[0].embedding, dtype=np.float32).tobytes()}

    result: Dict[bytes, Any] = await search_redis_dao.index_search(query, query_params=query_params)

    assert result["total_results".encode()] == 1
