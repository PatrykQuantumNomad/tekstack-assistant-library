import json
import os
from typing import Dict, List

import pytest
from pytest import FixtureRequest
from redis.commands.search.field import NumericField, TextField
from testcontainers.redis import RedisContainer

from src.openai_utils.dao.redis_dao_factory import RedisDAOFactory
from src.openai_utils.dao.redis_dao_search import SearchRedisDAO
from src.openai_utils.job.indexer.vector.redis_adapter import RedisAdapter
from src.openai_utils.model.index import Vector


@pytest.fixture(scope="function")
def search_redis_dao(request: FixtureRequest, redis_container: RedisContainer) -> SearchRedisDAO:
    """Fixture to provide SearchRedisDAO object."""

    # Generate a unique index name based on the test function's name
    search_index_name = f"index_{request.node.name}"

    # Connection configuration
    host = redis_container.get_container_host_ip()
    port: int = int(redis_container.get_exposed_port(6379))
    db = 0
    password = None  # Assuming no password for the test container
    max_connections = 10  # Arbitrary number, adjust as needed

    # Create the DAO
    dao = RedisDAOFactory.create_redis_dao(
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
    assert isinstance(dao, SearchRedisDAO), "Expected a SearchRedisDAO instance"

    return dao


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_add_index(search_redis_dao: SearchRedisDAO):
    """Test to add vectors to the search index."""

    # Given
    redis_adapter = RedisAdapter(search_redis_dao)
    # setup the and create the index
    redis_adapter.setup()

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
    redis_adapter.add_vectors(vectors)

    # Then

    # Verify if the index has been created
    indices = search_redis_dao.list_indexes()

    # Use the search_index_name attribute of the search_redis_dao to get the index name
    assert search_redis_dao.search_index_name.encode() in indices

    # Verify if the vectors have been added to the index
    result = search_redis_dao.index_search("*")
    assert len(result.docs) == 2
