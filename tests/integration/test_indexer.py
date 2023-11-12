# import os
# from typing import Any, Dict

# import numpy as np
# import pytest
# import pytest_asyncio
# from pytest import FixtureRequest
# from redis.commands.search.query import Query
# from tekstack_assistant.service.openai_service import OpenAIService
# from testcontainers.redis import RedisContainer

# from src.tekstack_assistant.dao.redis_dao_factory_async import AsyncRedisDAOFactory
# from src.tekstack_assistant.dao.redis_dao_search_async import AsyncSearchRedisDAO
# from src.tekstack_assistant.exception.custom_exceptions import IndexingError
# from src.tekstack_assistant.job.indexer.vector.indexer import VectorIndexer
# from src.tekstack_assistant.job.indexer.vector.jsonl_parser import JSONLVectorParser
# from src.tekstack_assistant.job.indexer.vector.redis_adapter import RedisAdapter

# MODEL = "text-embedding-ada-002"


# @pytest_asyncio.fixture(scope="function")
# def search_redis_dao(
#     request: FixtureRequest, redis_container: RedisContainer
# ) -> AsyncSearchRedisDAO:
#     """Fixture to provide AsyncSearchRedisDAO object."""

#     # Generate a unique index name based on the test function's name
#     search_index_name = f"index_{request.node.name}"

#     # Connection configuration
#     host = redis_container.get_container_host_ip()
#     port: int = int(redis_container.get_exposed_port(6379))
#     db = 0
#     password = None  # Assuming no password for the test container
#     max_connections = 10  # Arbitrary number, adjust as needed

#     # Create the DAO
#     dao = AsyncRedisDAOFactory.create_redis_dao(
#         dao_type="search",
#         host=host,
#         port=port,
#         db=db,
#         password=password,
#         max_connections=max_connections,
#         search_index_name=search_index_name,
#         decode_responses=False,
#     )

#     # Assert that the returned DAO is indeed a AsyncSearchRedisDAO
#     assert isinstance(dao, AsyncSearchRedisDAO), "Expected a AsyncSearchRedisDAO instance"

#     return dao


# @pytest.mark.asyncio
# async def test_vector_indexing(search_redis_dao: AsyncSearchRedisDAO, set_openai_key):
#     """Test Vector Indexing."""

#     # Given

#     # Configure the JSON parser
#     file_path = os.path.join(os.path.dirname(__file__), "data", "jsonl_job.jsonl")
#     json_parser = JSONLVectorParser(file_path=file_path, chunk_size=10)

#     # Configure the Redis adapter
#     redis_adapter = RedisAdapter(redis_dao=search_redis_dao)

#     # Configure the indexer
#     indexer = VectorIndexer(parser=json_parser, database=redis_adapter, max_active_tasks=2)

#     # When
#     try:
#         await indexer.index()
#     except IndexingError:
#         assert False, "IndexingError occurred during the indexing process."

#     # Then

#     # Verify if the records have been added to the index
#     result: Dict[bytes, Any] = await search_redis_dao.index_search("*")
#     assert result["total_results".encode()] == 75

#     # Query the vector
#     question = "What is A001"

#     # convert the question into a vector
#     params = OpenAIService.set_params(model=MODEL)
#     response = OpenAIService.process_embedding(params, question)
#     query_embedding = np.array(response[0]["embedding"], dtype=np.float32)

#     # Query the vector
#     query = (
#         Query(f"*=>[KNN 10 @{RedisAdapter.VECTOR_FIELD_NAME} $vec as score]")
#         .sort_by("score")
#         .return_fields("input", "score")
#         .paging(0, 10)
#         .dialect(2)
#     )
#     query_params = {"vec": query_embedding.tobytes()}
#     result: Dict[bytes, Any] = await search_redis_dao.index_search(query, query_params=query_params)

#     assert result["total_results".encode()] == 10

#     # results: List[Dict[bytes, Any]] = result["results".encode()]
#     # extra_attributes: Dict[bytes, Any] = results[0]["extra_attributes".encode()]

#     # assert "A001" in extra_attributes["input".encode()].decode("utf-8")
